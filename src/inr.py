"""Image fitting with SIREN and ReLU with positional encoding, CPU only.

Reimplements the image-fitting path of https://github.com/vsitzmann/siren at
4df34baee3f0f9c8f351630992c1fe1f69114b5f (MIT, Copyright (c) 2020 Vincent Sitzmann):
the Siren class of explore_siren.ipynb and FCBlock, PosEncodingNeRF and init_weights_normal of modules.py.
"""
import math

import numpy as np
import torch
from PIL import Image
from torch import nn

OMEGA_0 = 30.0
SIDE = 256


def load_gray(name, side=SIDE):
    """A scikit-image bundled image as a grayscale side-by-side array in [-1, 1], center-cropped to a square."""
    import skimage.data

    arr = getattr(skimage.data, name)()
    img = Image.fromarray(arr).convert("L")
    w, h = img.size
    s = min(w, h)
    img = img.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
    img = img.resize((side, side), Image.BILINEAR)
    x = np.asarray(img, dtype=np.float32) / 255.0
    return torch.from_numpy(x * 2.0 - 1.0)


def grid_coords(side=SIDE):
    lin = torch.linspace(-1, 1, steps=side)
    return torch.stack(torch.meshgrid(lin, lin, indexing="ij"), dim=-1).reshape(-1, 2)


def psnr(pred, target):
    """utils.write_psnr of the upstream code: map [-1, 1] to [0, 1], clip the prediction, data range 1."""
    p = torch.clamp(pred / 2 + 0.5, 0.0, 1.0)
    t = target / 2 + 0.5
    mse = torch.mean((p - t) ** 2).item()
    return 10.0 * math.log10(1.0 / mse)


class SineLayer(nn.Module):
    """sin(scale * (W x + b)). The upstream layer uses scale = omega_0; folded=True moves omega_0 into W and b."""

    def __init__(self, n_in, n_out, is_first, folded=False):
        super().__init__()
        self.linear = nn.Linear(n_in, n_out)
        self.scale = 1.0 if folded else OMEGA_0
        bound = 1.0 / n_in if is_first else math.sqrt(6.0 / n_in) / OMEGA_0
        with torch.no_grad():
            self.linear.weight.uniform_(-bound, bound)

    def forward(self, x):
        return torch.sin(self.scale * self.linear(x))


class Siren(nn.Module):
    def __init__(self, hidden=256, hidden_layers=3, folded=False):
        super().__init__()
        layers = [SineLayer(2, hidden, True, folded)]
        layers += [SineLayer(hidden, hidden, False, folded) for _ in range(hidden_layers)]
        final = nn.Linear(hidden, 1)
        with torch.no_grad():
            b = math.sqrt(6.0 / hidden) / OMEGA_0
            final.weight.uniform_(-b, b)
        self.net = nn.Sequential(*layers, final)

    def forward(self, coords):
        return self.net(coords)

    def sine_parameters(self):
        return [p for m in self.net if isinstance(m, SineLayer) for p in m.parameters()]

    def output_parameters(self):
        return list(self.net[-1].parameters())


def fold(model):
    """Same function as `model`, with omega_0 multiplied into every sine layer's weights and biases."""
    out = Siren(hidden=model.net[0].linear.out_features, hidden_layers=len(model.net) - 2, folded=True)
    with torch.no_grad():
        for src, dst in zip(model.net, out.net):
            k = OMEGA_0 if isinstance(src, SineLayer) else 1.0
            lin_s = src.linear if isinstance(src, SineLayer) else src
            lin_d = dst.linear if isinstance(dst, SineLayer) else dst
            lin_d.weight.copy_(lin_s.weight * k)
            lin_d.bias.copy_(lin_s.bias * k)
    return out


class PosEncoding(nn.Module):
    """PosEncodingNeRF for 2-D input: coords, then sin and cos of 2^i pi c for i < L, L from the Nyquist rule."""

    def __init__(self, side=SIDE):
        super().__init__()
        self.num_frequencies = int(math.floor(math.log(1 / (2 * (2 * 1 / side)), 2)))
        self.out_dim = 2 + 2 * 2 * self.num_frequencies

    def forward(self, coords):
        parts = [coords]
        for i in range(self.num_frequencies):
            for j in range(2):
                c = coords[..., j : j + 1]
                parts += [torch.sin((2**i) * np.pi * c), torch.cos((2**i) * np.pi * c)]
        return torch.cat(parts, dim=-1)


class ReluPE(nn.Module):
    def __init__(self, side=SIDE, hidden=256, hidden_layers=3):
        super().__init__()
        self.pe = PosEncoding(side)
        dims = [self.pe.out_dim] + [hidden] * (hidden_layers + 1)
        layers = []
        for a, b in zip(dims[:-1], dims[1:]):
            layers += [nn.Linear(a, b), nn.ReLU()]
        layers.append(nn.Linear(hidden, 1))
        self.net = nn.Sequential(*layers)
        for m in self.net:
            if isinstance(m, nn.Linear):
                nn.init.kaiming_normal_(m.weight, a=0.0, nonlinearity="relu", mode="fan_in")

    def forward(self, coords):
        return self.net(self.pe(coords))


ARMS = ("siren", "siren_folded", "siren_folded_x30", "relu_pe")


def build(arm, seed, side=SIDE):
    torch.manual_seed(seed)
    if arm == "relu_pe":
        return ReluPE(side)
    model = Siren()
    return model if arm == "siren" else fold(model)


def param_groups(arm, model, lr):
    """siren_folded_x30 gives the folded sine layers a 30 times larger Adam step, which undoes the fold exactly up to Adam's eps."""
    if arm != "siren_folded_x30":
        return None
    return [{"params": model.sine_parameters(), "lr": lr * OMEGA_0}, {"params": model.output_parameters(), "lr": lr}]


def fit(model, target, lr, steps, record_every=50, param_groups=None):
    """Full-batch Adam on the mean squared error over every pixel, as in explore_siren.ipynb."""
    coords = grid_coords(int(math.isqrt(target.numel())))
    y = target.reshape(-1, 1)
    opt = torch.optim.Adam(param_groups if param_groups is not None else model.parameters(), lr=lr)
    curve = []
    for step in range(steps + 1):
        out = model(coords)
        if step % record_every == 0 or step == steps:
            curve.append({"step": step, "psnr": psnr(out.detach(), y)})
        if step == steps:
            break
        loss = ((out - y) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return curve

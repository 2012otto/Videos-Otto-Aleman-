"""Recorta la foto original de los audífonos (fondo blanco) sin comerse el cromo de las bisagras y sin halo blanco."""
import numpy as np
import skia
from scipy import ndimage


def disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx ** 2 + yy ** 2) <= r * r


def main(src="ottos/assets/audifonos_argom_original.webp", dst="ottos/assets/audifonos_cut.png"):
    a = skia.Image.open(src).toarray().astype(float)
    rgb = a[..., :3]
    mn = rgb.min(-1)
    obj = mn < 240
    obj[1834:] = False
    cl = ndimage.binary_closing(obj, structure=disk(10))
    # bisagras cromadas: cierre más fuerte solo ahí
    for (x0, x1, y0, y1) in ((400, 660, 860, 1120), (1370, 1660, 820, 1170)):
        sub = ndimage.binary_closing(obj[y0 - 60:y1 + 60, x0 - 60:x1 + 60], structure=disk(50))
        cl[y0:y1, x0:x1] |= sub[60:-60, 60:-60]
    lab, n = ndimage.label(~cl)
    sizes = ndimage.sum(~cl, lab, range(1, n + 1))
    bg = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 40000])
    mask = ~bg
    mask[1834:] = False
    mask[1760:] &= mn[1760:] < 200          # piso blanco entre las copas
    mask = ndimage.binary_opening(mask, structure=disk(2))
    mask = ndimage.binary_erosion(mask, structure=disk(1))
    dist = ndimage.distance_transform_edt(mask)
    # sin halo: en el borde, tomar el color más oscuro de alrededor (quita el blanco del fondo pegado)
    dark = np.stack([ndimage.minimum_filter(rgb[..., i], size=7) for i in range(3)], -1)
    edge = (dist < 4) & mask & (mn > 150)
    rgb2 = rgb.copy()
    rgb2[edge] = dark[edge]
    alpha = ndimage.gaussian_filter(mask.astype(float), 1.1) * (dist > 0.5)
    ys, xs = np.where(alpha > 0.5)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    out = np.dstack([rgb2 * alpha[..., None], alpha * 255])[y0 - 6:y1 + 6, x0 - 6:x1 + 6]
    skia.Image.fromarray(out.astype(np.uint8), colorType=skia.kBGRA_8888_ColorType,
                         alphaType=skia.kPremul_AlphaType).save(dst, skia.kPNG)


if __name__ == "__main__":
    main()

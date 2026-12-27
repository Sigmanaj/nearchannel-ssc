# -*- coding: utf-8 -*-
"""
Shared map style and helpers for the NearChannel figures.
"""

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D

# -----------------------------------------------------------------------------
# Paths
# -----------------------------------------------------------------------------
ScriptDir = os.path.dirname(os.path.abspath(__file__))       # .../analysis
GitDir = os.path.dirname(ScriptDir)                          # repository root
RawDir = os.environ.get("NC_RAW_DIR", os.path.join(GitDir, "raw"))   # raw datasets
FigDir = os.path.join(GitDir, "figures")
StatesFile = os.path.join(RawDir, "NC_conus.shp")             # lower 48 + DC
BasinsFile = os.path.join(RawDir, "NC_SelectedBasins.shp")    # 7 HUC6 basins (Fig. 1)
ElevFile = os.path.join(RawDir, "Elev_conus.tif")             # CONUS DEM in EPSG:5070

# -----------------------------------------------------------------------------
# Style
# -----------------------------------------------------------------------------
CRS = "EPSG:5070"          # CONUS Albers equal area
Font = "Arial"
fs = 10                    # base font size
fs_small = 9
FigWidth = 7.5             # inches, full page width
DPI = 400

StateLine = dict(color="black", linewidth=0.6)
BasinLine = dict(color="black", linewidth=1.2)
PointEdge = dict(edgecolors="black", linewidths=0.4)
PointSize = 30             # scatter marker area (pt^2)

# SSC color scale (mg/L)
SSC_cmap = "magma"
SSC_vmin = 0.515290255444834
SSC_norm = LogNorm(vmin=SSC_vmin, vmax=1e5)

# Elevation color ramp (m)
_elev_hsv = [(80/360, 1.00, 0.75), (83/360, 0.34, 0.93), (40/360, 0.45, 0.95), (35/360, 1.00, 0.61)]
Elev_cmap = mpl.colors.LinearSegmentedColormap.from_list("nc_elevation", [mpl.colors.hsv_to_rgb(c) for c in _elev_hsv], N=256)
Elev_clim = (-117, 4411)
Elev_norm = mpl.colors.Normalize(vmin=Elev_clim[0], vmax=Elev_clim[1])

RiverLine = dict(color="#4a90d9", linewidth=0.8)

# Observed/predicted classes for Fig. 7, in drawing order
RatioClasses = [
    dict(key="mid",  label="0.5 – 2",   lo=0.5, hi=2.0,    lo_incl=True,  hi_incl=True,  marker="o", color="#d4d4d4"),
    dict(key="up",   label="2 – 10",    lo=2.0, hi=10.0,   lo_incl=False, hi_incl=True,  marker="^", color="#f8bcbc"),
    dict(key="down", label="0.1 – 0.5", lo=0.1, hi=0.5,    lo_incl=True,  hi_incl=False, marker="v", color="#8fdcf2"),
    dict(key="up10", label="> 10",           lo=10., hi=np.inf, lo_incl=False, hi_incl=False, marker="^", color="#e3171c"),
    dict(key="dn10", label="< 0.1",          lo=0.0, hi=0.1,    lo_incl=False, hi_incl=False, marker="v", color="#1f6fe0"),
]
LegendOrder = ["up10", "up", "mid", "down", "dn10"]   # legend order


def set_style():
    """Matplotlib defaults for all maps."""
    mpl.rcParams.update({
        "font.family": Font,
        "font.size": fs,
        "mathtext.default": "regular",
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.linewidth": 1.0,
    })


# -----------------------------------------------------------------------------
# Data helpers
# -----------------------------------------------------------------------------
def load_states():
    return gpd.read_file(StatesFile).to_crs(CRS)


def load_basins():
    return gpd.read_file(BasinsFile).to_crs(CRS)


def load_rivers(states=None, max_rank=None):
    """Natural Earth 1:10m rivers clipped to CONUS, keeping scalerank <= max_rank."""
    import cartopy.io.shapereader as shpreader
    states = load_states() if states is None else states
    parts = []
    for name in ("rivers_lake_centerlines", "rivers_north_america"):
        g = gpd.read_file(shpreader.natural_earth(resolution="10m", category="physical", name=name))
        parts.append(g[["scalerank", "featurecla", "geometry"]])
    rivers = pd.concat(parts, ignore_index=True)
    rivers = rivers[rivers["featurecla"].str.contains("River", na=False)]
    if max_rank is not None:
        rivers = rivers[rivers["scalerank"] <= max_rank]
    rivers = gpd.GeoDataFrame(rivers, crs="EPSG:4326").to_crs(CRS)
    return gpd.clip(rivers, states.dissolve())


def load_elevation(target_width=3000):
    """CONUS DEM at reduced resolution: masked array, extent, and cell size."""
    import rasterio
    from rasterio.enums import Resampling
    with rasterio.open(ElevFile) as src:
        scale = src.width / target_width
        shape = (int(src.height / scale), int(src.width / scale))
        z = src.read(1, out_shape=shape, resampling=Resampling.average, masked=True).astype("float32")
        b = src.bounds
    cell = (b.right - b.left) / shape[1]
    return z, (b.left, b.right, b.bottom, b.top), cell


def shaded_elevation(z, cell, azdeg=315, altdeg=45, vert_exag=15, hillshade_alpha=0.55):
    """RGBA elevation image with a grey hillshade at hillshade_alpha."""
    from matplotlib.colors import LightSource
    zc = np.clip(z.filled(np.nan), *Elev_clim)
    rgb = Elev_cmap(Elev_norm(zc))[..., :3]
    ls = LightSource(azdeg=azdeg, altdeg=altdeg)
    hs = ls.hillshade(np.nan_to_num(z.filled(0)), vert_exag=vert_exag, dx=cell, dy=cell)
    out = rgb * (1 - hillshade_alpha) + hs[..., None] * hillshade_alpha
    return np.dstack([np.clip(out, 0, 1), (~np.ma.getmaskarray(z)).astype(float)])


def grey_hillshade(ax, states, strength=0.35, target_width=3000):
    """Grey hillshade clipped to CONUS."""
    from matplotlib.colors import LightSource
    z, extent, cell = load_elevation(target_width)
    hs = LightSource(315, 45).hillshade(np.nan_to_num(z.filled(0)), vert_exag=15, dx=cell, dy=cell)
    g = 1 - strength * (1 - hs)
    lims = ax.get_xlim(), ax.get_ylim()
    img = ax.imshow(np.dstack([g, g, g, (~np.ma.getmaskarray(z)).astype(float)]), extent=extent, origin="upper",
                    zorder=0, interpolation="bilinear")
    clip = outline_patch(ax, states)
    ax.add_patch(clip)
    img.set_clip_path(clip)
    ax.set_xlim(lims[0])
    ax.set_ylim(lims[1])
    return img


def outline_patch(ax, gdf):
    """Patch of the dissolved outline of gdf, for clipping rasters."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    geom = gdf.dissolve().geometry.iloc[0]
    polys = getattr(geom, "geoms", [geom])
    verts, codes = [], []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            xy = np.asarray(ring.coords)[:, :2]
            verts.append(xy)
            codes.append([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
    path = Path(np.concatenate(verts), np.concatenate(codes))
    return PathPatch(path, transform=ax.transData, facecolor="none", edgecolor="none")


NLDICache = os.path.join(GitDir, "data", "NLDI_cache")
NLDIUrl = "https://api.water.usgs.gov/nldi/linked-data/nwissite/USGS-{site}"
NLDIPaths = {"basin": "/basin", "main": "/navigation/UM/flowlines?distance=9999",
             "tribs": "/navigation/UT/flowlines?distance=9999"}


def nldi(site, what):
    """Basin, upstream mainstem, or upstream flowlines for a USGS gage from NLDI (cached in data/NLDI_cache)."""
    import requests
    site = str(site).replace("USGS", "").replace("-", "").strip()
    os.makedirs(NLDICache, exist_ok=True)
    cache = os.path.join(NLDICache, f"{site}_{what}.geojson")
    if not os.path.exists(cache):
        key = os.environ.get("API_USGS_PAT")   # optional USGS API key
        r = requests.get(NLDIUrl.format(site=site) + NLDIPaths[what], params={"api_key": key} if key else {}, timeout=300)
        r.raise_for_status()
        with open(cache, "w", encoding="utf-8") as f:
            f.write(r.text)
    return gpd.read_file(cache).set_crs(4326, allow_override=True).to_crs(CRS)


def extraction_area(site, pandb="P020_B5000"):
    """Near-channel extraction polygon for a site."""
    import shapely.wkt
    col = f"{pandb}_shp"
    df = pd.read_csv(os.path.join(GitDir, "data", "Shp_Out_merge.csv"), usecols=["SITE_NAME", col])
    name = "USGS" + str(site).replace("USGS", "").replace("-", "").strip()
    geom = shapely.wkt.loads(df.loc[df["SITE_NAME"] == name, col].iloc[0])
    return gpd.GeoDataFrame(geometry=[geom], crs="EPSG:5070").to_crs(CRS)


def sites_gdf(df, lon="LONGITUDE", lat="LATITUDE"):
    """Site points in the map projection from longitude/latitude."""
    return gpd.GeoDataFrame(df.copy(), geometry=gpd.points_from_xy(df[lon], df[lat]), crs="EPSG:4269").to_crs(CRS)


def ratio_class(ratio):
    """Class key for each observed/predicted ratio."""
    r = pd.Series(ratio)
    out = pd.Series(pd.NA, index=r.index, dtype="object")
    for c in RatioClasses:
        lo_ok = (r >= c["lo"]) if c["lo_incl"] else (r > c["lo"])
        if np.isinf(c["hi"]):
            hi_ok = pd.Series(True, index=r.index)
        else:
            hi_ok = (r <= c["hi"]) if c["hi_incl"] else (r < c["hi"])
        out[lo_ok & hi_ok] = c["key"]
    return out


# -----------------------------------------------------------------------------
# Figure helpers
# -----------------------------------------------------------------------------
def conus_axes(width=FigWidth, states=None, pad=0.01):
    """Figure and axes with the lower-48 state outlines."""
    set_style()
    states = load_states() if states is None else states
    xmin, ymin, xmax, ymax = states.total_bounds
    height = width * (ymax - ymin) / (xmax - xmin) * (1 + 4 * pad)
    fig, ax = plt.subplots(figsize=(width, height))
    states.boundary.plot(ax=ax, zorder=1, **StateLine)
    dx, dy = (xmax - xmin) * pad, (ymax - ymin) * pad
    ax.set_xlim(xmin - dx, xmax + dx)
    ax.set_ylim(ymin - dy, ymax + dy)
    ax.set_aspect("equal")
    ax.set_axis_off()
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax


def class_handles(counts=None, markersize=8):
    """Legend handles for the ratio classes, optionally with site counts."""
    by_key = {c["key"]: c for c in RatioClasses}
    handles = []
    for k in LegendOrder:
        c = by_key[k]
        label = c["label"] if counts is None else f'{c["label"]}  ({counts.get(k, 0)})'
        handles.append(Line2D([], [], linestyle="none", marker=c["marker"], markersize=markersize,
                              markerfacecolor=c["color"], markeredgecolor="black", markeredgewidth=0.5, label=label))
    return handles


def ratio_schematic(ax):
    """Key showing where each ratio class sits relative to the 1:1 line."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    t = np.array([0, 1])
    ax.fill_between(t, t - 0.30, t + 0.30, color="#e6e6e6", lw=0)
    ax.fill_between(t, t - 0.13, t + 0.13, color="#9a9a9a", lw=0)
    ax.plot(t, t, "--", color="black", lw=1)
    by_key = {c["key"]: c for c in RatioClasses}
    pts = {"mid": [(0.25, 0.27), (0.45, 0.47), (0.62, 0.58), (0.80, 0.82)],
           "up": [(0.18, 0.38), (0.42, 0.62), (0.62, 0.86)],
           "up10": [(0.10, 0.55), (0.30, 0.78), (0.48, 0.95)],
           "down": [(0.38, 0.17), (0.62, 0.40), (0.85, 0.62)],
           "dn10": [(0.55, 0.06), (0.78, 0.22), (0.95, 0.40)]}
    for k, xy in pts.items():
        c = by_key[k]
        xy = np.array(xy)
        ax.scatter(xy[:, 0], xy[:, 1], s=28, marker=c["marker"], color=c["color"], zorder=3, **PointEdge)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_linewidth(1.5)
    ax.spines["bottom"].set_linewidth(1.5)
    ax.set_xlabel("Predicted", fontsize=fs_small, labelpad=2)
    ax.set_ylabel("Observed", fontsize=fs_small, labelpad=2)
    return ax


# NLCD classes and MRLC legend colors
NLCD_colors = {11: "#466b9f", 12: "#d1def8", 21: "#dec5c5", 22: "#d99282", 23: "#eb0000", 24: "#ab0000",
               31: "#b3ac9f", 41: "#68ab5f", 42: "#1c5f2c", 43: "#b5c58f", 51: "#af963c", 52: "#ccb879",
               71: "#dfdfc2", 72: "#d1d182", 73: "#a3cc51", 74: "#82ba9e", 81: "#dcd939", 82: "#ab6c28",
               90: "#b8d9eb", 95: "#6c9fb8"}


def nlcd_cmap():
    """Colormap and norm for the NLCD class codes."""
    codes = sorted(NLCD_colors)
    cmap = mpl.colors.ListedColormap([NLCD_colors[c] for c in codes])
    norm = mpl.colors.BoundaryNorm([c - 0.5 for c in codes] + [codes[-1] + 0.5], cmap.N)
    return cmap, norm


MainStemLine = dict(color="#0b2a9e", linewidth=1.8)
TribLine = dict(color=RiverLine["color"], linewidth=0.5)
ExtractColor = "#d7191c"
GageStar = dict(marker="*", s=220, color="#40e0d0", edgecolors="black", linewidths=0.6)


def clip_raster(path, geom, res=50.0, resampling="nearest", pad=None):
    """Raster values inside geom on a grid with cell size res (m).

    Returns
    -------
    masked array, extent [x0, x1, y0, y1]
    """
    import rasterio
    from rasterio.warp import reproject, Resampling
    from rasterio.transform import from_origin
    from rasterio.features import geometry_mask
    pad = 2 * res if pad is None else pad
    x0, y0, x1, y1 = geom.bounds
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    w, h = int(np.ceil((x1 - x0) / res)), int(np.ceil((y1 - y0) / res))
    tr = from_origin(x0, y1, res, res)
    out = np.full((h, w), np.nan, dtype="float32")
    with rasterio.open(path) as src:
        reproject(source=rasterio.band(src, 1), destination=out, src_nodata=src.nodata, dst_transform=tr,
                  dst_crs=CRS, dst_nodata=np.nan, resampling=getattr(Resampling, resampling))
    outside = geometry_mask([geom], out_shape=(h, w), transform=tr, invert=False)
    arr = np.ma.masked_invalid(np.where(outside, np.nan, out))
    return arr, [x0, x0 + w * res, y1 - h * res, y1]


def geom_patch(ax, geom, **kw):
    """Patch for a shapely (multi)polygon, for clipping images."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    polys = getattr(geom, "geoms", [geom])
    verts, codes = [], []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            xy = np.asarray(ring.coords)[:, :2]
            verts.append(xy)
            codes.append([Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY])
    kw.setdefault("facecolor", "none")
    kw.setdefault("edgecolor", "none")
    return PathPatch(Path(np.concatenate(verts), np.concatenate(codes)), transform=ax.transData, **kw)


def _long_axis_angle(geom):
    """Angle (degrees) of the long side of the minimum rotated rectangle around geom."""
    xy = np.asarray(geom.minimum_rotated_rectangle.exterior.coords)[:4]
    edges = np.diff(np.vstack([xy, xy[:1]]), axis=0)
    e = edges[np.argmax(np.hypot(edges[:, 0], edges[:, 1]))]
    return np.degrees(np.arctan2(e[1], e[0]))


def extraction_figure(site, gage_xy, layer_labels=("Layer 1", "Layer 2", "Layer 3", "Layer 4"), layer_data=None, pandb="P020_B5000",
                      hillshade_path=None, rotate=False, stack_frac=0.55, stack_step=0.42, gap=0.10, width=FigWidth,
                      label_ha="left", tuck=True, clearance=0.04, legend_h=0.24, text_fs=None):
    """Fig. 2: basin with the extraction area, and the extraction polygon as a stack of dataset clips.

    Parameters
    ----------
    layer_data : list of dict
        One dict per layer: path, cmap, and optionally res, resampling, norm, stretch.
    hillshade_path : str
        DEM for the hillshade behind the basin.
    rotate : bool
        Turn the stacked copies so the long axis is horizontal.
    """
    from shapely import affinity
    from matplotlib.transforms import Affine2D
    tfs = fs if text_fs is None else text_fs     # pt
    k_fs = tfs / fs
    legend_h = legend_h * k_fs
    from matplotlib.colors import LightSource
    set_style()
    basin, main, tribs = nldi(site, "basin"), nldi(site, "main"), nldi(site, "tribs")
    ext = extraction_area(site, pandb)
    eg0 = ext.geometry.iloc[0]
    # map extent
    bx0, by0, bx1, by1 = np.r_[np.minimum(basin.total_bounds[:2], ext.total_bounds[:2]),
                               np.maximum(basin.total_bounds[2:], ext.total_bounds[2:])]
    bw, bh = bx1 - bx0, by1 - by0
    n = len(layer_labels)

    # stacked layer copies
    c = eg0.centroid
    angle = -_long_axis_angle(eg0) if rotate else 0.0
    angle = (angle + 90) % 180 - 90
    eg = affinity.rotate(eg0, angle, origin=c)
    eh = eg.bounds[3] - eg.bounds[1]
    scale = min(1.5, stack_frac * bh / (eh * (1 + (n - 1) * stack_step)))
    eg = affinity.scale(eg, scale, scale, origin=c)
    ex0, ey0, ex1, ey1 = eg.bounds
    eh = ey1 - ey0
    step = stack_step * eh
    dys = [by1 - ey1 - k * step for k in range(n)]

    def place(dx):
        return [affinity.translate(eg, dx, d) for d in dys]

    dx = bx1 + gap * bw - ex0
    legend_left = None
    if tuck:
        # place the stack and legend beside the basin
        from shapely.geometry import box as _box
        keep_out = basin.geometry.iloc[0].union(eg0).buffer(clearance * bw)
        stack_bottom0 = by1 - ey1 - (n - 1) * step + ey0

        def leftmost(ok, lo, hi):
            """Smallest x in [lo, hi] for which ok(x) is True."""
            if ok(lo):
                return lo
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                lo, hi = (lo, mid) if ok(mid) else (mid, hi)
            return hi

        dx = leftmost(lambda d: not any(g.intersects(keep_out) for g in place(d)), bx0 - ex0, dx)
        leg_box = lambda x: _box(x, stack_bottom0 - (0.04 + legend_h) * bh, x + 0.40 * bw, stack_bottom0 - 0.04 * bh)
        stack_left = ex0 + dx
        legend_left = leftmost(lambda x: not leg_box(x).intersects(keep_out), stack_left, max(stack_left, bx1 + clearance * bw))
    layers = place(dx)

    x_lab = max(g.bounds[2] for g in layers) + 0.03 * bw
    x_right = x_lab + 0.45 * bw
    fig, ax = plt.subplots(figsize=(width, width * bh / (x_right - bx0) * 1.04))

    if hillshade_path:
        z, zext = clip_raster(hillshade_path, basin.geometry.iloc[0].union(eg0), res=60, resampling="average")
        hs = LightSource(315, 45).hillshade(z.filled(np.nanmean(z)), vert_exag=2, dx=60, dy=60)
        g = 1 - 0.45 * (1 - hs)
        img = ax.imshow(np.dstack([g, g, g, (~np.ma.getmaskarray(z)).astype(float)]), extent=zext, origin="upper", zorder=0)
        img.set_clip_path(geom_patch(ax, basin.geometry.iloc[0]))
    tribs.plot(ax=ax, zorder=1, **TribLine)
    ext.plot(ax=ax, color=ExtractColor, alpha=0.75, edgecolor="none", zorder=2)
    main.plot(ax=ax, zorder=3, **MainStemLine)
    basin.boundary.plot(ax=ax, color="black", linewidth=1.0, zorder=4)
    ax.scatter([gage_xy[0]], [gage_xy[1]], zorder=5, **{**GageStar, "s": GageStar["s"] * k_fs})

    clips = []
    for k, (g, lab) in enumerate(zip(layers, layer_labels)):
        z = 10 + 2 * k
        ax.add_patch(geom_patch(ax, g, facecolor="#efefef", zorder=z))
        if layer_data and layer_data[k].get("path"):
            d = layer_data[k]
            arr, aext = clip_raster(d["path"], eg0, res=d.get("res", 50.0), resampling=d.get("resampling", "nearest"))
            norm = d.get("norm") or mpl.colors.Normalize(*np.nanpercentile(arr.compressed(), d.get("stretch", (2, 98))))
            T = (Affine2D().rotate_deg_around(c.x, c.y, angle).translate(-c.x, -c.y).scale(scale)
                 .translate(c.x, c.y).translate(dx, dys[k]))
            im = ax.imshow(arr, extent=aext, origin="upper", cmap=d["cmap"], norm=norm, interpolation="nearest",
                           zorder=z + 0.5)
            im.set_transform(T + ax.transData)
            clip = geom_patch(ax, g)
            ax.add_patch(clip)
            im.set_clip_path(clip)
            clips.append(dict(label=lab, vmin=norm.vmin, vmax=norm.vmax, n=int(arr.count())))
        ax.add_patch(geom_patch(ax, g, facecolor="none", edgecolor="black", linewidth=1.8, zorder=z + 1))
        # layer labels
        y_mid = 0.5 * (layers[0].bounds[3] + layers[-1].bounds[1])
        y_lab = y_mid + (0.5 * (n - 1) - k) * step
        x_txt = x_lab + 0.21 * bw if label_ha == "center" else x_lab
        ax.text(x_txt, y_lab, lab, fontsize=tfs, va="center", ha=label_ha, zorder=30)

    handles = [Line2D([], [], linestyle="none", marker="*", markersize=12 * k_fs, markerfacecolor=GageStar["color"],
                      markeredgecolor="black", markeredgewidth=0.6, label=f"USGS-{str(site).replace('USGS', '')}"),
               Line2D([], [], label="Main channel", color=MainStemLine["color"], linewidth=MainStemLine["linewidth"] * k_fs),
               Line2D([], [], label="Tributaries", color=TribLine["color"], linewidth=1.0 * k_fs),
               Line2D([], [], linestyle="none", marker="o", markersize=11 * k_fs, markerfacecolor=ExtractColor,
                      markeredgecolor="none", alpha=0.75, label="Extracted area")]
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.set_xlim(bx0 - 0.02 * bw, x_right)
    ax.set_ylim(by0 - 0.02 * bh, by1 + 0.02 * bh)
    stack_bottom = min(g.bounds[1] for g in layers)
    leg_left = legend_left if legend_left is not None else min(g.bounds[0] for g in layers)
    leg_x = (leg_left - (bx0 - 0.02 * bw)) / (x_right - (bx0 - 0.02 * bw))
    leg_y = (stack_bottom - 0.04 * bh - (by0 - 0.02 * bh)) / (1.04 * bh)
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(leg_x, leg_y), frameon=False, fontsize=tfs,
              handletextpad=0.4, borderaxespad=0.0)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    return fig, ax, clips


def h_colorbar(fig, rect, mappable, label, ticks=None):
    """Horizontal colorbar at rect = [left, bottom, width, height] in figure coordinates."""
    cax = fig.add_axes(rect)
    cb = fig.colorbar(mappable, cax=cax, orientation="horizontal", ticks=ticks)
    cax.set_title(label, fontsize=fs, pad=3)
    cax.tick_params(which="major", length=4, width=1, labelsize=fs_small, pad=2)
    cax.tick_params(which="minor", length=2, width=0.8)
    cb.outline.set_linewidth(0.8)
    return cb


def _savefig_retry(fig, path, tries=5, **kw):
    """fig.savefig with a few retries."""
    import time
    for i in range(tries):
        try:
            return fig.savefig(path, **kw)
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(1.0 + i)


def save_fig(fig, name, formats=("png", "pdf"), transparent=True, dpi=DPI):
    """Save to figures/ as png and pdf, plus a transparent png."""
    os.makedirs(FigDir, exist_ok=True)
    paths = []
    for f in formats:
        p = os.path.join(FigDir, f"{name}.{f}")
        meta = {"CreationDate": None} if f == "pdf" else None
        _savefig_retry(fig, p, dpi=dpi, bbox_inches="tight", pad_inches=0.05, metadata=meta)
        paths.append(p)
    if transparent:
        p = os.path.join(FigDir, f"{name}_t.png")
        _savefig_retry(fig, p, dpi=dpi, bbox_inches="tight", pad_inches=0.05, transparent=True)
        paths.append(p)
    return paths

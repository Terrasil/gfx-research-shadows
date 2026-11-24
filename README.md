# gfx-research-shadows

[![C++20](https://img.shields.io/badge/C%2B%2B-20-00599C.svg)](https://en.cppreference.com/w/cpp/20)
[![OpenGL 4.6](https://img.shields.io/badge/OpenGL-4.6-5586A4.svg)](https://www.opengl.org/)
[![CMake](https://img.shields.io/badge/CMake-3.25%2B-064F8C.svg)](https://cmake.org/)

A directional-shadow renderer for testing geometric blocker-gap aggregation under matched shadow-map, search and filtering settings.

[Method](#method) · [Build](#build) · [Controls](#controls) · [Experiments](#experiments) · [References](#references)

## Method

For eligible blocker samples $i$, let $g_i>0$ be the biased depth-test gap in normalized light depth and $w_i$ its sample weight. With angular radius $\theta$, light depth range $D$, light-plane extent $E$, and maximum radius $r_{\max}$ in light-plane coordinates, the two filter radii are

```math
\begin{aligned}
A&=\frac{\sum_i w_i g_i}{\sum_i w_i},&
G&=\exp\left(\frac{\sum_i w_i\log(\max(g_i,10^{-8}))}{\sum_i w_i}\right),\\
\kappa&=\frac{D\tan\theta}{E},&
r_{\mathrm{arith}}&=\min(r_{\max},\kappa s A),&
r_{\mathrm{geo}}&=\min(r_{\max},\kappa\min(A,G)).
\end{aligned}
```

The eligibility test uses the same depth bias for both arms. Nearest selection gives unit weights. Interpolated blocker modes can produce fractional weights. The scale $s$ changes the arithmetic filter radius after blocker search. If there are no eligible blockers, visibility is one. The independent reference integrates directional visibility over the light's angular disk using rays against the scene boxes.

## Build

Requirements are CMake 3.25+, a C++20 compiler, Ninja, Python 3 with Jinja2, and a desktop OpenGL 4.6 Core driver. The initial CMake configuration downloads the pinned gfx-research-base revision and its dependencies. A local checkout can be supplied with `-DGFX_RESEARCH_BASE_LOCAL_PATH=../gfx-research-base`.

```powershell
python -m pip install jinja2
cmake -S . -B out/build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build out/build --parallel
ctest --test-dir out/build --output-on-failure
```

On Linux, run the same build commands and omit `.exe` when launching an executable.

## Controls

Launch `gfx-research-shadows.exe` from your build or `gfx-research-shadows-0.31.2.exe` from the extracted Windows package. The application title displays `Shadow Research 0.31.2`. The viewer provides the interactive Scene, Shadow, Camera and Tests tabs. The Shadow tab exposes the method, warp, budgets and arithmetic radius scale. The older suites also cover PCF, DPCF, CHS, moment maps, GSM and angular-map representations.

In **Tests**, **Run publication test** starts the full all-method benchmark. **Run PCSS publication test** starts the paired arithmetic-versus-geometric PCSS experiment. Both sections also offer quick and smoke profiles. Select the Dense stress scene to benchmark the current method under that workload. Each run shows progress and writes to a new folder under `results`.

The all-method suite flushes each stage to `run_progress.csv` before rendering, timing or saving captures. The last row identifies the active case if a run stops. Large ARR renders use scissor tiles with the full viewport and all configured rays at every pixel. Tiled ARR GPU time sums the draw intervals and excludes the waits between draws. The run manifest records the tile work limit and application version.

## Experiments

```powershell
.\out\build\gfx-research-shadows.exe --pcss-scale-study=smoke --output=results/pcss-smoke
python tools/analyze_pcss.py results/pcss-smoke
.\out\build\gfx-research-shadows.exe --pcss-scale-study=paper --output=results/pcss-paper
python tools/analyze_pcss.py results/pcss-paper
```

Use `quick` for a 320 × 180 run through all scene types. The paper profile uses 1280 × 720 pixels, maps of 1024² and 2048², NDC strengths 0 and 8, equal 24- or 48-sample budgets for both methods and five timed blocks. On Linux, `--headless` selects EGL.

| Output | Contents |
|---|---|
| `pcss_calibration.csv` | Seven arithmetic scales ranked by equal-scene penumbra RMSE on single-caster scenes |
| `pcss_held_out.csv` | Matched visibility and gradient errors, reference convergence and paired time deltas on six scenes |
| `pcss_timing.csv` / `pcss_reference.csv` | Raw GPU samples and lower-versus-higher angular sample checks |
| `captures/` | Linear visibility maps for one representative overlap case |

The study fits one radius scale on the calibration scenes. Its held-out error stands alongside both the unscaled arithmetic result and the reference-halving error in the raw tables.


## High-accuracy angular-reference verification

A new **separate** `highref` profile checks the existing geometric and seven arithmetic-radius variants against an **8192-direction** exact-box reference, with a matched **4096-direction** convergence check. It uses four distinct existing overlapping-blocker geometries (`mixed-overlap`, `hidden-layer`, `dense`, `crossing`), 1280×720, a 2048² map, warp 8, 48+48 taps, a 1.5° source, and three timed blocks. No historical `paper`/`quick` parameters are changed.

```powershell
.\out\build\gfx-research-shadows.exe --pcss-scale-study=highref --output=results/pcss-highref
python tools/analyze_pcss.py results/pcss-highref
```

This is **reference-convergence verification**, not a new independent-mesh benchmark. The reference retains the exact AABB scene representation; no generalization to arbitrary meshes is claimed. This profile can be computationally expensive because of 8192-ray integration. Evaluate the generated `pcss_reference.csv` before revising a manuscript.

## References

1. Randima Fernando. [Percentage-Closer Soft Shadows](https://download.nvidia.com/developer/presentations/2005/SIGGRAPH/PCSS.pdf). SIGGRAPH, 2005.
2. William T. Reeves, David H. Salesin and Robert L. Cook. [Rendering Antialiased Shadows with Depth Maps](https://doi.org/10.1145/37401.37435). SIGGRAPH, 1987.

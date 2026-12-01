# R01 — Immutable R00 browser reproduction

## 2026-11-30 — actual WebGL2 software-render gate passed; pending review

The previously blocked render path now works with headed Chromium 144.0.7559.96 under Xvfb and ANGLE/Vulkan SwiftShader. Default headless, headless SwiftShader and headed default context probes still returned null. No physical GPU was available. Reference: [Chromium SwiftShader docs](https://github.com/chromium/chromium/blob/main/docs/gpu/swiftshader.md), CPU software implementation; use only trusted local test content with these flags.

- [Executed harness](verify_camera.py) · [Actual evidence](2026-11-30-webgl2-evidence.json). Both Git blobs exactly match local tested files. R00 HTML matches original blob on main, candidate branch and source commit.
- The exact original HTML rendered first, via page.set_content. Actual attached vertex and fragment shaders compiled, program linked, 24-bit depth, gl.getError=0, 7/7 numeric metrics identical to R00. No JS page errors.
- Same seed 27, reset, positive impulse, eight single steps on two test-only pages (16³ grid, 4,096 tracers, dt=1/30, 32 iterations). One inserted read-only snapshot hook exposes tracer array, metrics, running, projection and pending inputs; no mutation of solver. At pause yaw/pitch 26/-15 → 103/31 degrees, 18,567 of 582,407 screenshot pixels changed; bright pixels 4,464 → 4,301. All 12,288 coordinates and exposed state identical; after one identical additional step A/B maximum tracer delta 0, metrics identical. This is not a full hidden solver memory comparison.
- Positive and negative impulse, single step, reset, projection toggle and resume/pause passed via UI handler invocation; yaw/pitch values assigned directly; pointer drag and native file navigation not specifically exercised. 13/13 harness checks passed, software WebGL2 only. Actual screenshots emitted by the harness; pixel hashes are in evidence. No GPU benchmark, WebGPU, device, performance, XR or artist claim.

Reproduce from this research directory with already available Python/Playwright/Pillow and trusted Chromium:
```sh
xvfb-run -a python experiments/R01-browser-reproduction/verify_camera.py experiments/R00-periodic-fluid/index.html --chromium /usr/bin/chromium --output r01-camera-output
```
On an actual supported desktop omit xvfb-run and use --hardware for a native renderer (record actual adapter; flag alone is not proof). Original failed evidence below retained. R01 candidate is BROWSER_TESTED / review PENDING; physical hardware remains UNVERIFIED. Do not start R02 until explicit review or waiver. Conditional next hypothesis: a fixed sphere with no-through boundary reduces normal wall velocity and penetration versus same-seed periodic baseline; no dynamic obstacles yet.

2026-11-27 · One hypothesis: R00 is numerically reproducible in Chromium and the actual WebGL2 renderer/controls can be verified without modifying simulation state through camera operations.

Result: **partial pass; round BLOCKED**. R00 remains the baseline. The CPU numerical subgate passed all seven checks in a real Chromium page in both default and requested SwiftShader launch configurations, with the same reported values as R00. WebGL2 context creation returned null in both; no 3D draw, shader compilation, live controls, camera invariance or hardware claim. No new solver or artistic preset. Separate creative PR #73 remains untouched.

[Exact R00 HTML](../R00-periodic-fluid/index.html) · [Evidence](evidence.json) · [Reproduction harness](reproduce.py). The HTML blob is 48c9e539570f08d04c3ac77b12d8e41934ca8607 (11,735 bytes), identical to source commit cf9bf0bc31256dfc40cf8f1b7cafea7f88d3ecc5. No solver changes. The runner only executes the existing page and generates evidence and screenshots. Source verification: MDN [getContext](https://developer.mozilla.org/en-US/docs/Web/API/HTMLCanvasElement/getContext) explains null context; [WebGL drawing-buffer behavior](https://registry.khronos.org/webgl/specs/latest/1.0/) describes why delayed readPixels is not a reliable frame capture. No external code copied.

## Executed command

Run from this research directory, with Python and Playwright already available, and a trusted Chromium installed (choose your actual executable):
```sh
python experiments/R01-browser-reproduction/reproduce.py experiments/R00-periodic-fluid/index.html --chromium /usr/bin/chromium --output r01-output
```
The initial file:// navigation attempt was blocked by environment policy; the actual successful run used page.set_content with hash-verified unmodified HTML. Two screenshots show the numeric report and absence of render output. No binary artifact was uploaded. Runner exit 0 represents only the numeric/UI subgate, NOT complete R01.

## Next single gate: actual renderer and camera invariance

On a trusted WebGL2-capable browser, open the existing HTML locally. Confirm the CPU status rather than the no-WebGL or Renderer error message. Record browser/OS/adapter and actual frame; test reset, pause, positive/negative impulses, single step and projection toggle. For reproducible camera A/B, create two test-only instrumented page instances (do not change baseline): capture live tracer arrays and metrics before/after paused yaw/pitch, compare exact arrays and step counts, then apply the same single step to both and compare results. Test-only hook must not write to solver state. Require nonblank visual render and camera-dependent image change; do not infer from source. Capture screenshots and errors, note shader compile/link status and distinguish software vs hardware. Until this is exercised, mark all those checks BLOCKED/UNVERIFIED. Do not advance to R02 obstacle until this gate is reviewed or explicitly waived. Artist review: accept the numerical baseline and supply a supported browser run or authorize a documented waiver; no new artistic approval inferred.

No changes to production, music, existing deployment, workflows, other repos, R00, or A03. No auto-merge.

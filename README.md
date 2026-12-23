# FEBio_all_on_GPU

**English** | [繁體中文](README.zh-TW.md)

**gpufe: an implicit nonlinear finite-element solver that runs every stage on the GPU (assembly, contact, Newton
iteration, sparse direct solve) and reads FEBio-format models.** Written in Python with PyTorch, CuPy and NVIDIA cuDSS.
The repository also holds the verification harness used to test it: pre-registered checks, a run wrapper that refuses
unregistered or modified-code runs, conclusion audits, and one status file from which every summary sentence is generated.

> **This is not FEBio.** gpufe is an independent solver that reads the FEBio 2.5 input format and copies FEBio's
> formulations where stated, so that its results can be compared with FEBio line by line. It is not affiliated with or
> endorsed by the FEBio project. For production runs of FEBio itself on the GPU, see the companion repository
> [GPU-FEBio-Converger](https://github.com/astcgt/GPU-FEBio-Converger) (FEBio 4.13 with a cuDSS linear-solver plugin).

## Status: research code; verification closed with open items; the solver is not verified

**The verification plan was closed on 2026-12-24 with items that are unfinished or not passed. Closing ends the work on the
plan; it is not a pass.** The closing sentence: closed: 2026-12-24; 8 of the 23 numbered items passed in full; 14 gpufe items (V2, V5, V6, V8, V9, V10, V12, V13, V14, V16, V18, V20, V21, V23) ended as unfinished or not passed, each accepted by a written general answer of the project lead (2026-12-22, 2026-12-23, 2026-12-24) that the authors read as the recommended option of their decision list; none of the answers names an item by its number; each can be revoked; the solver is not verified; restriction R04 stays, and the accepted option says for good: gpufe results are not used to rank a design or to give a verdict, the label GPUFE stays suspended, design verdicts stay on FEBio; the acceptance closes the plan and lifts nothing.

Of the 23 numbered items 8 passed in full (V1, V3, V4, V7, V11, V15, V19, V22) and 2 sub-items passed (V2a, V5b); V1: passed with a gap accepted by a written general answer of the project lead: the plan names load curves against FEBio, but no FEBio output lists curve points; node sets and surfaces were not compared; the interpolation of smooth curves was not tested here; V7: passed only with the option deterministic on (off by default; on for runs that are compared); with the default settings two runs differ by 1.2e-4 mm and 0.003 mm and the item does not pass; V15: the plan says dissipation >= 0; the registration allowed -1 % of the external work and read -0.45 %, which a later development run traced to the starting point of the test's own books (touching surfaces already carry a contact force of 3.2 N from the rounded penalty; with the books started there the lowest value is -0.0001 %); 160 increments were chosen from development runs; a rigid rotation of the contact pair during a run was not tested; V19: the first registered verdict was not passed (the check "a run with and without plot output is the same run" failed 2 of 2); a second registered check (state bit-identical before and after every plot call, 580 of 580) passed, and the status was raised by the rule written in that registration; V2a: passed by the rule of its registration (2026-12-23, GPUFE_V2A) with the proviso written there: only the element stress was compared; the assembly of the nodal internal forces was not compared independently, and the rigid resultant has only a development number of one static design. What was compared: FEBio node positions of the same state put into gpufe; 2 designs not used in the development of V2a (one had been used in the development of the V1d check, both had been read by the V1 reader checks), 3 states each up to t 2, 51 judged block-states, largest relative difference 1.41e-5 against the threshold 1e-4; the controls (one parameter per material changed by 0.1 %) read 3.5e-4 to 1.0e-3 at the last state. Also listed by the registered runs, not judged, not part of the registered proviso: resultant on the driven rigid bodies of the two dynamic designs, relative 4.5e-8 to 5.9e-7 (contains an inertia term that was not checked). The cage blocks carry load only in the last state; 3 cage blocks of p146 at t 1.5 were not judged (noise floor above the rule).

Not passed or open: V2 FAILED_PART, V5 DEV, V6 OPEN*, V8 FAILED, V9 FAILED_PART, V10 OPEN, V12 FAILED_PART, V13 OPEN, V14 OPEN, V16 FAILED_PART, V17 NOT_GPUFE, V18 OPEN, V20 FAILED_PART, V21 FAILED_PART, V23 OPEN. (FAILED_PART: some registered parts failed. OPEN: no registered check has passed: the item was not started, or, marked *, a registered check of it was not passed. DEV: development results only; the registrations made gave no verdict that moves the status. NOT_GPUFE: an item about FEBio, not about gpufe.)

Restriction in our own study: R04 stays: gpufe results are not used to rank a design or to give a verdict; label GPUFE suspended. In plain words: gpufe results are for development and
cross-checks only, and closing the plan did not change that. The item table with links to every conclusion audit is in
[results/gpufe_verify/VERIFICATION.md](results/gpufe_verify/VERIFICATION.md); the plan with every pass rule is
[docs/GPUFE_VERIFICATION_PLAN.md](docs/GPUFE_VERIFICATION_PLAN.md). The records were written in Traditional Chinese; each
Markdown record carries a complete English translation first and the Chinese original below it. The status lines above are generated from
[results/gpufe_verify/status.json](results/gpufe_verify/status.json) at export (source commit 8f01d62), not typed.

## What the solver does

| Part | File | What it implements |
|---|---|---|
| Input | `gpufe/feb.py` | Reader for FEBio 2.5 `.feb` files. Only the features it supports are read; any other keyword raises an error, so nothing is silently ignored. |
| Elements and materials | `gpufe/mech.py`, `gpufe/kern.py` | Total-Lagrangian tet4 and hex8 (hex8 three-field form for uncoupled materials). Neo-Hookean, orthotropic, Holmes-Mow, fiber-exp-pow, uncoupled Gent, prestrain, nonlinear springs. Formulas follow the FEBio 4 user manual. |
| Model | `gpufe/model.py` | Element groups, rigid bodies, boundary conditions, pressure loads, contact interfaces, as torch tensors on the GPU. |
| Contact | `gpufe/contact.py` | Node-to-facet penalty contact after FEBio's sliding-elastic and tied-elastic interfaces: Coulomb friction with stick memory, optional return mapping of the stick anchor, smoothed contact onset, two-pass option. |
| Newton solver | `gpufe/newton.py` | Newton iteration with the exact element tangent (forward-mode autodiff), rigid-body degrees of freedom by a prolongation matrix, line search, sparse direct solve with NVIDIA cuDSS through `nvmath-python`, static and dynamic (generalized-alpha) steps, automatic step cutting. |
| Base solver | `gpufe/solver.py` | Load curves, steps and boundary-condition handling shared by both solvers; an explicit adaptive dynamic-relaxation solver (the first version). |
| Output | `gpufe/xplt_write.py`, `common/xplt.py` | Writer and reader of FEBio `.xplt` plot files (format 3.x). V19 checked that the study's own read-out programs give the same numbers from a gpufe plot file as from FEBio data passed through the writer; other post-processing tools were not tested. |

## Requirements

- Linux, an NVIDIA GPU with CUDA 12, Python 3.10 or later.
- `pip install -r requirements.txt` (PyTorch, CuPy, nvmath-python with cuDSS, NumPy).
- FEBio 4 (`febio4`) only for the checks that compare with FEBio. Copy `config.example.json` to `config.json` and set
  `febio_bin` (or set the environment variables `FEBIO_BIN` and `MKL_LIB`).

## Quick start

```bash
cp config.example.json config.json            # then edit febio_bin
cd gpufe
CUDA_VISIBLE_DEVICES=0 python gate1_patch.py        # homogeneous patch tests, gpufe vs FEBio on identical input
CUDA_VISIBLE_DEVICES=0 python gate1b_equilibrium.py # non-homogeneous equilibrium vs FEBio
CUDA_VISIBLE_DEVICES=0 python gate1c_friction.py    # sliding block: Coulomb ratio vs FEBio
CUDA_VISIBLE_DEVICES=0 python gate1d_stick_memory.py # a sticking interface must not creep under cyclic shear
CUDA_VISIBLE_DEVICES=0 python gate1e_dynamic.py     # dynamic step vs FEBio, same time integration
```

5 of 5 gate checks passed when rerun from a fresh clone of this repository; the largest difference from the shipped reports was 6e-09 of the largest value of the same quantity (relative to the value itself, up to 2.0, on values near zero) (one spring case of `gate1_patch.py` needs the study model and was skipped): see
[results/gpufe_verify/fresh_clone_reproduction.json](results/gpufe_verify/fresh_clone_reproduction.json).

To solve your own model:

```python
import sys; sys.path.insert(0, 'gpufe')
import feb, model, newton
s = newton.NewtonSolver(model.build(feb.read('my_model.feb')), dict(verbose=True))
s.run()
```

## Which checks run without private data

The checks were written for a cervical-spine implant study. The study models are not in this repository.

- **Run to completion from a fresh clone of this repository** (they write their own small models; list generated from [results/gpufe_verify/fresh_clone_programs.json](results/gpufe_verify/fresh_clone_programs.json)): `gpufe/gate1_patch.py` (FEBio), `gpufe/gate1b_equilibrium.py` (FEBio), `gpufe/gate1c_friction.py` (FEBio), `gpufe/gate1d_stick_memory.py`, `gpufe/gate1e_dynamic.py` (FEBio), `gpufe/verify/v11_sliding_ratio.py` (FEBio), `gpufe/verify/v12_stick_hold.py` (FEBio), `gpufe/verify/v15_frame_energy.py` (FEBio), `gpufe/verify/v16_anchor_rule.py` (FEBio). (FEBio) = also runs FEBio 4 for comparison. `v16_anchor_rule.py` also needs a FEBio build with the stick-memory patch of GPU-FEBio-Converger (`FEBIO_STICKMEM_BIN`).
- **The other programs** in `gpufe/verify/` were not run from a clone. Many take the path of a model as an argument (the study models are private); 8 of them also import modules that are not in this repository or refer to the private study folder (`GPUFE_STUDY_ROOT`): `gate2_fsu.py`, `v01_reader_audit.py`, `v16_stickmem_hold_facts.py`, `v17a_hold.py`, `v17f_block_patch.py`, `v17h_block_slip_onset.py`, `v19_plot.py`, `v21a_window_start.py`. [gpufe/verify/CHECK_DEPENDENCIES.json](gpufe/verify/CHECK_DEPENDENCIES.json) lists, per program, the modules it imports that are missing here and its references to the study folder. They are published so that the method of each check can be read.

## The verification harness

How a check becomes a claim, in five steps, and how a plan ends. See [harness/WORKFLOW.md](harness/WORKFLOW.md).

1. **Pre-register** the check: what is measured, the pass rule, and the predicted result, committed before the run.
2. **Run through `gpufe/verify/regrun.sh`**: it refuses a run when the registration is not committed, when the solver
   code differs from the commit, or when the run name was used before; it records the code state before and after.
   With `REGRUN_MIN_FREE_MIB` set, it also refuses while the card lacks free memory, and that refusal does not use up the name.
3. **Audit the conclusion** in a fixed seven-part form (claim, method, data, background, logic, scale, what cannot be
   claimed) before the result is stated anywhere.
4. **One status file** (`results/gpufe_verify/status.json`): `gpufe/verify/status.py --check` verifies that every passed
   item has a passing audit and that every record uses the generated count sentence.
5. **Scan before every push** (`harness/scan_gate.sh`): the push stops on any hit (server paths, e-mail addresses,
   names that must not appear).

Two additions that came from our own mistakes. `gpufe/verify/refine_check.py`, run on a pair of reports, exits non-zero when the
first increment of a refinement comparison is not refined (one of our development comparisons had missed an effect that sat only in the first
increment). A plan can be **closed** with open items only when every open item carries a written acceptance: `status.json` then carries
`closed`, `status.py --check` requires a dated acceptance text on every open item (it cannot tell whether the text is true),
and closing lifts no restriction. In our own closing the acceptances are general answers of the project lead that we read as
the recommended options; none of them names an item by its number.

## Repository layout

```
gpufe/                  solver core and the gate checks
gpufe/verify/           verification programs, run wrapper, provenance, status check
common/xplt.py          FEBio plot-file reader
docs/                   verification plan (English translation first, Chinese original below)
results/gpufe_verify/   status.json, generated VERIFICATION.md, gate reports, registered read-outs,
                        pre-registrations and conclusion audits (v2/; English translation first, Chinese original below)
harness/                workflow description and the push scan
EXPORT_MANIFEST.json    source commit, every file, every change made on export, files withheld
```

## What this first version leaves out

Some FEBio findings of the project are still under review. The programs and records that rest on them (the V20 item)
are withheld. One explanatory comment in `gpufe/solver.py` (the auto-penalty option `'febio'`) is shortened; the code
itself is unchanged, so the formula stays visible in the code.
`EXPORT_MANIFEST.json` lists every withheld file and every change made on export.

## License and citation

MIT (see [LICENSE](LICENSE)). If you use gpufe, please cite this repository ([CITATION.cff](CITATION.cff)) and FEBio:
Maas SA, Ellis BJ, Ateshian GA, Weiss JA. FEBio: Finite Elements for Biomechanics. J Biomech Eng 134(1), 2012.

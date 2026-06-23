# Localization Evidence

Generated: 2026-06-12T23:59:38
Instance: `mwaskom__seaborn-3010`

## Boundary

This file supports a localization-guidance attempt. It is not a patch and not an evaluation result.

## A1 failure summary from artifacts

- has_patch: `False`
- patch_line_count: `0`
- has_complete_marker: `False`
- run_exit: `124`
- has_no_tool_warning: `True`
- repeated_git_diff_count: `52`

## Candidate source-file mentions

- `regression.py` count=90
- `seaborn/_stats/regression.py` count=72
- `_stats/regression.py` count=16
- `seaborn/seaborn/_core/plot.py` count=8
- `seaborn/seaborn/_stats/regression.py` count=4
- `seaborn/regression.py` count=4
- `/code/seaborn/seaborn/_stats/regression.py` count=4
- `seaborn/seaborn/_core/groupby.py` count=2
- `seaborn/_core/groupby.py` count=2

## Traceback context chunks

### Lines 49-98

```text
- You must either apply a minimal source-code edit or explicitly inspect another
candidate source file.
- Empty git diff means failure; continue inspecting and editing instead of 
finishing.

Repair objective:
Make all FAIL_TO_PASS tests pass while preserving PASS_TO_PASS tests.

Before finishing, you MUST run:
  cd /testbed && git diff

After showing the git diff, finish by running exactly:
  echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT

User:
Please solve the following SWE-bench issue using the human-engineered repair 
prompt.

Instance details and issue:

PolyFit is not robust to missing data
```python
so.Plot([1, 2, 3, None, 4], [1, 2, 3, 4, 5]).add(so.Line(), so.PolyFit())
```

<details><summary>Traceback</summary>

```python-traceback
---------------------------------------------------------------------------
LinAlgError                               Traceback (most recent call last)
File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/IPython/core/f
ormatters.py:343, in BaseFormatter.__call__(self, obj)
    341     method = get_real_method(obj, self.print_method)
    342     if method is not None:
--> 343         return method()
    344     return None
    345 else:

File ~/code/seaborn/seaborn/_core/plot.py:265, in Plot._repr_png_(self)
    263 def _repr_png_(self) -> tuple[bytes, dict[str, float]]:
--> 265     return self.plot()._repr_png_()

File ~/code/seaborn/seaborn/_core/plot.py:804, in Plot.plot(self, pyplot)
    800 """
    801 Compile the plot spec and return the Plotter object.
    802 """
    803 with theme_context(self._theme_with_defaults()):
--> 804     return self._plot(pyplot)

```

### Lines 53-102

```text

Repair objective:
Make all FAIL_TO_PASS tests pass while preserving PASS_TO_PASS tests.

Before finishing, you MUST run:
  cd /testbed && git diff

After showing the git diff, finish by running exactly:
  echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT

User:
Please solve the following SWE-bench issue using the human-engineered repair 
prompt.

Instance details and issue:

PolyFit is not robust to missing data
```python
so.Plot([1, 2, 3, None, 4], [1, 2, 3, 4, 5]).add(so.Line(), so.PolyFit())
```

<details><summary>Traceback</summary>

```python-traceback
---------------------------------------------------------------------------
LinAlgError                               Traceback (most recent call last)
File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/IPython/core/f
ormatters.py:343, in BaseFormatter.__call__(self, obj)
    341     method = get_real_method(obj, self.print_method)
    342     if method is not None:
--> 343         return method()
    344     return None
    345 else:

File ~/code/seaborn/seaborn/_core/plot.py:265, in Plot._repr_png_(self)
    263 def _repr_png_(self) -> tuple[bytes, dict[str, float]]:
--> 265     return self.plot()._repr_png_()

File ~/code/seaborn/seaborn/_core/plot.py:804, in Plot.plot(self, pyplot)
    800 """
    801 Compile the plot spec and return the Plotter object.
    802 """
    803 with theme_context(self._theme_with_defaults()):
--> 804     return self._plot(pyplot)

File ~/code/seaborn/seaborn/_core/plot.py:822, in Plot._plot(self, pyplot)
    819 plotter._setup_scales(self, common, layers, coord_vars)
    821 # Apply statistical transform(s)
--> 822 plotter._compute_stats(self, layers)
```

### Lines 140-189

```text
nomial.py:668, in polyfit(x, y, deg, rcond, full, w, cov)
    666 scale = NX.sqrt((lhs*lhs).sum(axis=0))
    667 lhs /= scale
--> 668 c, resids, rank, s = lstsq(lhs, rhs, rcond)
    669 c = (c.T/scale).T  # broadcast scale coefficients
    671 # warn on rank reduction, which indicates an ill conditioned matrix

File <__array_function__ internals>:180, in lstsq(*args, **kwargs)

File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/numpy/linalg/l
inalg.py:2300, in lstsq(a, b, rcond)
   2297 if n_rhs == 0:
   2298     # lapack can't handle n_rhs = 0 - so allocate the array one larger 
in that axis
   2299     b = zeros(b.shape[:-2] + (m, n_rhs + 1), dtype=b.dtype)
-> 2300 x, resids, rank, s = gufunc(a, b, rcond, signature=signature, 
extobj=extobj)
   2301 if m == 0:
   2302     x[...] = 0

File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/numpy/linalg/l
inalg.py:101, in _raise_linalgerror_lstsq(err, flag)
    100 def _raise_linalgerror_lstsq(err, flag):
--> 101     raise LinAlgError("SVD did not converge in Linear Least Squares")

LinAlgError: SVD did not converge in Linear Least Squares

```

</details>


Required workflow:
1. Inspect the repository with targeted commands.
2. Open the relevant source file and inspect the exact function/class body.
3. Identify the smallest source-code change needed.
4. Apply the patch.
4. Run the most relevant local test(s) if possible.
5. Show the final git diff.
6. Finish with:
   echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT

Constraints:
- Work only inside /testbed.
- Do not modify tests.
- Do not produce an empty patch.
- Do not add unrelated refactors.
- Return a valid git diff patch only through the repository changes.
```

### Lines 142-191

```text
    667 lhs /= scale
--> 668 c, resids, rank, s = lstsq(lhs, rhs, rcond)
    669 c = (c.T/scale).T  # broadcast scale coefficients
    671 # warn on rank reduction, which indicates an ill conditioned matrix

File <__array_function__ internals>:180, in lstsq(*args, **kwargs)

File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/numpy/linalg/l
inalg.py:2300, in lstsq(a, b, rcond)
   2297 if n_rhs == 0:
   2298     # lapack can't handle n_rhs = 0 - so allocate the array one larger 
in that axis
   2299     b = zeros(b.shape[:-2] + (m, n_rhs + 1), dtype=b.dtype)
-> 2300 x, resids, rank, s = gufunc(a, b, rcond, signature=signature, 
extobj=extobj)
   2301 if m == 0:
   2302     x[...] = 0

File 
~/miniconda3/envs/seaborn-py39-latest/lib/python3.9/site-packages/numpy/linalg/l
inalg.py:101, in _raise_linalgerror_lstsq(err, flag)
    100 def _raise_linalgerror_lstsq(err, flag):
--> 101     raise LinAlgError("SVD did not converge in Linear Least Squares")

LinAlgError: SVD did not converge in Linear Least Squares

```

</details>


Required workflow:
1. Inspect the repository with targeted commands.
2. Open the relevant source file and inspect the exact function/class body.
3. Identify the smallest source-code change needed.
4. Apply the patch.
4. Run the most relevant local test(s) if possible.
5. Show the final git diff.
6. Finish with:
   echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT

Constraints:
- Work only inside /testbed.
- Do not modify tests.
- Do not produce an empty patch.
- Do not add unrelated refactors.
- Return a valid git diff patch only through the repository changes.
────────────────────────────────────────────────────────────────────────────────

```


## Suggested localization note

The A1 run timed out without producing a patch. The traceback signal points to NumPy polyfit/least-squares failure: `LinAlgError: SVD did not converge in Linear Least Squares`. The next repair attempt should localize the Seaborn regression path that calls polynomial fitting or regression estimation, then add a minimal guard/fallback for degenerate data rather than looping on empty `git diff`.

## Suggested next log

Use intervention_type=`localization_guidance`, patch_author_source=`no_patch`, human_role=`failure_analyst` unless you actually edit code.

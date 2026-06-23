# E3 Batch 01 General-Agent Final Lock

## Summary

- Total instances: 10
- Completed: 10
- Resolved true: 1
- Resolved false: 9
- General success rate: 0.10
- Patch candidates requiring eval: 0

## Outcome Counts

                     general_outcome  count
                     empty_diff_loop      8
patch_produced_interrupted_no_submit      1
         wrong_file_irrelevant_patch      1


## Final Rows

                     instance_id         repo                      general_outcome                    primary_failure_type resolved            repair_needed
            django__django-10914       django patch_produced_interrupted_no_submit  no_complete_marker_or_manual_interrupt     true                       no
    matplotlib__matplotlib-18869   matplotlib                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
              psf__requests-2674          psf                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
             pydata__xarray-3364       pydata                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
         pylint-dev__pylint-5859   pylint-dev                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
        pytest-dev__pytest-11143   pytest-dev                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
scikit-learn__scikit-learn-10297 scikit-learn                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
        sphinx-doc__sphinx-10325   sphinx-doc          wrong_file_irrelevant_patch                        wrong_file_focus    false targeted_repair_required
              sympy__sympy-11400        sympy                      empty_diff_loop wrong_environment_command_or_empty_diff    false targeted_repair_required
            django__django-10924       django                      empty_diff_loop                         empty_diff_loop    false targeted_repair_required
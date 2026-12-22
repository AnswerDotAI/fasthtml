# htmx compatibility checker fixtures

Small scripts for testing `htmx_compat_checker.py`.

The checker infers one version for the entire file. `fast_app()` and `FastHTML()` default to htmx 4. Use `--target 2` for older apps that relied on the previous default. If the file selects both versions, specify `--target` to get findings.

```bash
python ../htmx_compat_checker.py --path v2_compatible.py
python ../htmx_compat_checker.py --path v4_compatible.py
python ../htmx_compat_checker.py --path v2_incompatible_v4_attrs.py
python ../htmx_compat_checker.py --path v4_incompatible_v2_attrs.py
```

The compatible files should exit `0`. The incompatible files should print findings and exit `1`.

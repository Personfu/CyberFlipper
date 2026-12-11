# Offline PAN-OS patch triage

For [CVE-2026-0342](../../docs/advisories/CVE-2026-0342.md), use a local CSV from an approved inventory. Python 3.10+ standard library only; no network, installation, or credentials.

```sh
python tools/patch_triage/panos_0342.py tools/patch_triage/example.csv
python -m unittest discover -s tools/patch_triage -p 'test_*.py'
```

CSV columns: `asset_id,product,running_version,active_saml`. Accepted product labels: `PAN-OS`, `Panorama`, `Cloud NGFW`, `Prisma Access`. Use `yes`, `no`, or `unknown` for active SAML. Use short sanitized asset aliases rather than device addresses. Example rows are synthetic.

- `MEETS_LISTED_FLOOR`: this exact release train is listed, and the installed build meets its published floor. Still verify HA and service health.
- `BELOW_LISTED_FLOOR`: an exact listed floor is higher than the recorded build, and SAML is recorded as active or unknown. Check the current vendor matrix and change process.
- `NO_ACTIVE_SAML_RECORDED`: this older build has no active SAML according to the supplied inventory. This is not a version fix; validate the configuration and patch plan.
- `NOT_AFFECTED_PRODUCT`: vendor lists Cloud NGFW as unaffected.
- `REVIEW_VENDOR`: unsupported, unrecognized, or ambiguous version/product. Confirm against the vendor; don't assume fixed.

The checked-in snapshot evaluates only the explicitly listed release trains with published fixes as of December 11, 2026. It does not guess the status of later minor trains or releases with a future ETA. Review the advisory before acting. No BADUSB file, proof of concept, live checking, or automatic upgrade is included.

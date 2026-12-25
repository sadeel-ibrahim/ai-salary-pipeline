Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
python jobs\country_mapper.py
python jobs\build_economics_mart.py
python jobs\validate_quality.py

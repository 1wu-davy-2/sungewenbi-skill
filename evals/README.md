# 评测说明

`evals.json` 保存可重复的代表性输入和验收断言。评测重点不是判断某一段文字“像不像某个人”，而是检查：事实是否保留、身份是否稳定、长度是否可验收、来源不足时是否先澄清、以及跨客户端副本是否一致。

建议每次修改后运行：

```powershell
python scripts/check_skill_package.py
python -m unittest discover -s tests -v
```

长文样本另用 `scripts/validate_output.py` 检查 5700–6300 个去空白可见字符。生成的草稿和差异报告放在被 `.gitignore` 忽略的 `sunge-wenbi-workspace/`，不要把用户私密内容提交进仓库。

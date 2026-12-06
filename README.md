# shop-unit-calc

Small Python CLI for common machine-shop unit conversions.

机加工常用单位换算的小型 Python 命令行工具。

## Features / 功能

- Length: mm ↔ inch (exact: 1 inch = 25.4 mm)
- Cutting speed: SFM ↔ RPM (imperial diameter), or m/min ↔ RPM (metric diameter)
- Feed rate: `fz × z × n` → mm/min or ipm

长度：毫米 ↔ 英寸（精确：1 英寸 = 25.4 毫米）  
切削速度：SFM ↔ 转速（英制直径），或 m/min ↔ 转速（公制直径）  
进给：每齿进给 × 齿数 × 转速 → mm/min 或 ipm

## Formulas / 公式

```
inch = mm / 25.4
mm   = inch × 25.4

RPM  = (SFM × 12) / (π × D_inch)
SFM  = (RPM × π × D_inch) / 12

RPM     = (Vc_m/min × 1000) / (π × D_mm)
Vc_m/min = (RPM × π × D_mm) / 1000

feed = fz × z × n
```

These are textbook definitions. This tool does **not** recommend cutting data for any material.

以上为教科书定义。本工具**不**针对任何材料给出推荐切削参数。

## Requirements / 依赖

Python 3.9+ (stdlib only).

仅需 Python 3.9+（标准库）。

## Usage / 用法

```bash
# Length
python3 shop_unit_calc.py length --mm 25.4
python3 shop_unit_calc.py length --inch 1

# Speed (example calculation only — not a recommended cutting condition)
python3 shop_unit_calc.py speed --sfm 300 --diameter-inch 0.5
python3 shop_unit_calc.py speed --m-per-min 100 --diameter-mm 12
python3 shop_unit_calc.py speed --rpm 2000 --diameter-inch 0.5
python3 shop_unit_calc.py speed --rpm 2650 --diameter-mm 12

# Feed
python3 shop_unit_calc.py feed --fz 0.1 --teeth 4 --rpm 1000
python3 shop_unit_calc.py feed --fz 0.004 --teeth 4 --rpm 1000 --unit inch
```

## Tests / 测试

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT © 2026 Steven Yu

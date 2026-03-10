import pandas as pd
import os
import sys

DATA_DIR = r"d:\软件\game\教学案例（北大）\data"
VALID_YEARS = [2022, 2023, 2024]
FINANCIAL_TYPES = {
    "资产负债表": "资产负债表",
    "利润表": "利润表",
    "现金流量表": "现金流量表"
}

_cache = {}

def get_file_path(year, financial_type):
    return os.path.join(DATA_DIR, f"{year}年{financial_type}.xlsx")

def extract_indicator_name(header):
    if pd.isna(header):
        return ""
    return str(header).split('\n')[0].strip()


def load_financial_data(year, financial_type):
    cache_key = f"{year}_{financial_type}"
    if cache_key in _cache:
        return _cache[cache_key]
    
    file_path = get_file_path(year, financial_type)
    if not os.path.exists(file_path):
        return None
    df = pd.read_excel(file_path)
    _cache[cache_key] = df
    return df


def search_security(df, security_name):
    if df is None:
        return []
    matches = df[df['证券名称'] == security_name]
    return matches.index.tolist()


def format_output(company_row):
    if company_row is None:
        return "未找到数据"

    result = []
    result.append(f"证券代码: {company_row['证券代码']}")
    result.append(f"证券名称: {company_row['证券名称']}")
    
    for col in company_row.index:
        if col not in ['证券代码', '证券名称']:
            value = company_row[col]
            if pd.notna(value):
                clean_name = extract_indicator_name(col)
                result.append(f"{clean_name}: {value}")

    return "\n".join(result)


def validate_year(year_str):
    try:
        year = int(year_str)
        if year in VALID_YEARS:
            return year
    except ValueError:
        pass
    return None


def validate_financial_type(ftype_str):
    for key in FINANCIAL_TYPES:
        if key in ftype_str:
            return FINANCIAL_TYPES[key]
    return None


def main():
    print("=" * 50)
    print("财务表查询系统")
    print("=" * 50)

    security_name = input("请输入证券名称：").strip()
    if not security_name:
        print("证券名称不能为空")
        return

    year_str = input("请输入年份（2022-2024）：").strip()
    year = validate_year(year_str)
    if year is None:
        print(f"年份无效，请输入 {VALID_YEARS} 中的一个")
        return

    financial_type_str = input("请输入财务表类型（资产负债表/利润表/现金流量表）：").strip()
    financial_type = validate_financial_type(financial_type_str)
    if financial_type is None:
        print("财务表类型无效，请输入：资产负债表、利润表 或 现金流量表")
        return

    df = load_financial_data(year, financial_type)
    if df is None:
        print(f"未找到 {year}年{financial_type} 的数据文件")
        return

    indices = search_security(df, security_name)

    if len(indices) == 0:
        print(f"未找到证券名称为 '{security_name}' 的记录")
        return
    elif len(indices) > 1:
        print(f"找到多个匹配的证券，请选择：")
        for i, idx in enumerate(indices):
            print(f"{i+1}. {df.iloc[idx]['证券名称']} ({df.iloc[idx]['证券代码']})")
        choice = input("请输入序号选择（直接回车退出）：").strip()
        if not choice:
            return
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(indices):
                row_idx = indices[choice_idx]
            else:
                print("无效选择")
                return
        except ValueError:
            print("无效输入")
            return
    else:
        row_idx = indices[0]

    company_row = df.iloc[row_idx]

    print("\n" + "=" * 50)
    print(f"{year}年{financial_type}")
    print("=" * 50)
    print(format_output(company_row))


if __name__ == "__main__":
    main()

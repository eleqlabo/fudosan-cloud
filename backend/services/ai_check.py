import os

import anthropic

from utils.claude_client import create_message_with_retry

AI_CHECK_PROMPT = """あなたは不動産契約書のチェック専門AIです。
提供された契約情報を確認し、以下の観点でリスクを評価してください：
- 契約期間の妥当性
- 賃料・敷金・礼金の相場との乖離
- 特記事項に法的リスクがある記述がないか
リスクレベル（高/中/低）と改善提案を返してください。"""


def check_contract(contract_data: dict) -> dict:
    """契約書をAIチェックしてリスク評価を返す"""
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    contract_text = f"""
契約情報:
- 契約期間: {contract_data.get('start_date')} 〜 {contract_data.get('end_date')}
- 月額賃料: {contract_data.get('rent')} 円
- 敷金: {contract_data.get('deposit')} 円
- 礼金: {contract_data.get('key_money')} 円
- ステータス: {contract_data.get('status')}
"""
    if contract_data.get("notes"):
        contract_text += f"- 特記事項: {contract_data['notes']}\n"

    try:
        response = create_message_with_retry(
            client,
            model="claude-opus-4-5",
            max_tokens=800,
            system=[
                {
                    "type": "text",
                    "text": AI_CHECK_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            messages=[{"role": "user", "content": contract_text}],
        )
        result_text = response.content[0].text.strip()

        # リスクレベルを簡易パース
        risk_level = "低"
        if "リスクレベル：高" in result_text or "リスクレベル: 高" in result_text:
            risk_level = "高"
        elif "リスクレベル：中" in result_text or "リスクレベル: 中" in result_text:
            risk_level = "中"

        return {
            "risk_level": risk_level,
            "analysis": result_text,
            "contract_data": contract_data,
        }

    except Exception as e:
        return {
            "risk_level": "不明",
            "analysis": f"AIチェックエラー: {str(e)}",
            "contract_data": contract_data,
        }

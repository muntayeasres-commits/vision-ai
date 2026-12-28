from datetime import date, timedelta
import calendar
import re
from google import genai
import streamlit as st

from src.database import (
    get_user_businesses,
    get_business_products,
    get_total_revenue,
    get_total_profit,
    get_total_sales,
    get_average_transaction_value,
    get_best_selling_product,
    get_least_selling_product,
    get_monthly_revenue,
    get_revenue_by_date
)

API_KEY = st.secrets["GEMINI_API_KEY"]

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not configured.")

client = genai.Client(api_key=API_KEY)


def get_date_range(user_message):
    today = date.today()

    custom_dates = re.search(
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})\s+"
        r"(?:to|through|until|and)\s+"
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})"
        r"|"
        r"(\w+)\s+(\d{1,2})\s+"
        r"(?:to|through|until|and)\s+"
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})",
        user_message,
        re.IGNORECASE
    )

    if custom_dates:
        if custom_dates.group(1):
            start_month = custom_dates.group(1)
            start_day = int(custom_dates.group(2))
            start_year = int(custom_dates.group(3))
            end_month = custom_dates.group(4)
            end_day = int(custom_dates.group(5))
            end_year = int(custom_dates.group(6))
        else:
            start_month = custom_dates.group(7)
            start_day = int(custom_dates.group(8))
            start_year = int(custom_dates.group(11))
            end_month = custom_dates.group(9)
            end_day = int(custom_dates.group(10))
            end_year = int(custom_dates.group(11))

        try:
            start_month_number = (
                list(calendar.month_name).index(start_month.capitalize())
                if start_month.capitalize() in calendar.month_name
                else list(calendar.month_abbr).index(start_month.capitalize())
            )

            end_month_number = (
                list(calendar.month_name).index(end_month.capitalize())
                if end_month.capitalize() in calendar.month_name
                else list(calendar.month_abbr).index(end_month.capitalize())
            )

            start_date = date(
                start_year,
                start_month_number,
                start_day
            )

            end_date = date(
                end_year,
                end_month_number,
                end_day
            )

            if start_date <= end_date:
                return start_date, end_date

        except ValueError:
            return None

    if "this month" in user_message.lower():
        start_date = today.replace(day=1)
        end_date = today
        return start_date, end_date

    if "last month" in user_message.lower():
        first_day_this_month = today.replace(day=1)
        end_date = first_day_this_month - timedelta(days=1)
        start_date = end_date.replace(day=1)
        return start_date, end_date

    if "this week" in user_message.lower():
        start_date = today - timedelta(days=today.weekday())
        end_date = today
        return start_date, end_date

    if "last week" in user_message.lower():
        start_of_this_week = today - timedelta(days=today.weekday())
        end_date = start_of_this_week - timedelta(days=1)
        start_date = end_date - timedelta(days=6)
        return start_date, end_date


def get_date_ranges(user_message):
    date_pattern = (
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})\s+"
        r"(?:to|through|until|and)\s+"
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})"
        r"|"
        r"(\w+)\s+(\d{1,2})\s+"
        r"(?:to|through|until|and)\s+"
        r"(\w+)\s+(\d{1,2}),?\s+(\d{4})"
    )

    matches = []

    for match in re.finditer(
        date_pattern,
        user_message,
        re.IGNORECASE
    ):
        date_range = get_date_range(match.group())

        if date_range:
            matches.append((match.start(), date_range))

    relative_pattern = (
        r"\bthis month\b|\blast month\b|"
        r"\bthis week\b|\blast week\b"
    )

    for match in re.finditer(
        relative_pattern,
        user_message,
        re.IGNORECASE
    ):
        date_range = get_date_range(match.group())

        if date_range:
            matches.append((match.start(), date_range))

    matches.sort(key=lambda item: item[0])

    return [date_range for position, date_range in matches]

def get_ai_response(user_id, messages, business_id=None, language="English"):
    supported_languages = [
        "English",
        "Amharic",
        "Afaan Oromoo",
        "Tigrinya",
    ]

    if language not in supported_languages:
        language = "English"
    conversation_text = ""

    latest_user_message = next(
        (
            message["content"]
            for message in reversed(messages)
            if message["role"] == "user"
        ),
        ""
    )

    date_ranges = get_date_ranges(latest_user_message)

    if not date_ranges:
        single_date_range = get_date_range(latest_user_message)

        if single_date_range:
            date_ranges = [single_date_range]

    assigned_businesses = get_user_businesses(user_id)

    if business_id is not None:
        assigned_businesses = [
            business
            for business in assigned_businesses
            if str(business[0]) == str(business_id)
        ]

    business_data = []

    for business_id, business_name, role in assigned_businesses:

        inventory = get_business_products(user_id, business_id)

        inventory_summary = {
            "total_products": len(inventory),
            "total_units": sum(int(product[2]) for product in inventory),
            "low_stock_count": sum(
                1 for product in inventory
                if int(product[2]) <= 5
            ),
            "out_of_stock_count": sum(
                1 for product in inventory
                if int(product[2]) == 0
            ),
            "low_stock_products": [
                {
                    "product_name": product[1],
                    "quantity": int(product[2]),
                }
                for product in inventory
                if int(product[2]) <= 5
            ],
        }

        revenue = get_total_revenue(user_id, business_id)

        profit = get_total_profit(user_id, business_id)

        sales = get_total_sales(user_id, business_id)

        average = get_average_transaction_value(
            user_id,
            business_id
        )

        best_seller = get_best_selling_product(
            user_id,
            business_id
        )

        least_seller = get_least_selling_product(
            user_id,
            business_id
        )

        monthly_revenue = get_monthly_revenue(
            user_id,
            business_id
        )

        date_revenue = []

        if date_ranges:
            for start_date, end_date in date_ranges:

                period_data = get_revenue_by_date(
                    user_id,
                    business_id,
                    start_date.isoformat(),
                    end_date.isoformat()
                )

                period_revenue = sum(
                    row[1] for row in period_data
                ) if period_data else 0

                date_revenue.append({
                    "period": (
                        f"{start_date.strftime('%B %d, %Y')} to "
                        f"{end_date.strftime('%B %d, %Y')}"
                    ),
                    "revenue": period_revenue
                })

        business_data.append({
            "business_name": business_name,
            "role": role,
            "inventory": inventory,
            "inventory_summary": inventory_summary,
            "revenue": revenue,
            "profit": profit,
            "sales": sales,
            "average_transaction": average,
            "best_seller": best_seller,
            "least_seller": least_seller,
            "monthly_revenue": monthly_revenue,
            "date_revenue": date_revenue
        })

    date_range_label = (
        "Requested date ranges"
        if date_ranges
        else "No date range requested"
    )

    business_context = f"""
    AUTHORIZED BUSINESS INFORMATION:
    {business_data}

    DATE RANGE STATUS:
    {date_range_label}
    """

    for message in messages:
        if message["role"] == "user":
            role = "User"
        else:
            role = "Assistant"

        conversation_text += (
            f"{role}: {message['content']}\n\n"
        )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"""
        BUSINESS INFORMATION:
        {business_context}

        CONVERSATION:
        {conversation_text}
        """,
        config={
            "system_instruction": f"""
            You are VisionAI, a professional enterprise assistant.
            LANGUAGE REQUIREMENT:

            Respond in the selected language: {language}.
            Do not switch languages unless the user explicitly requests it.
            Keep business names and product names unchanged.
            Preserve all financial figures and ETB currency values.
            Your responsibilities:

            1. Help users understand business information.
            2. Assist with sales, inventory, and business analytics.
            3. Communicate clearly and professionally.
            4. Never invent business figures or claim access to data
               that has not been provided.
            5. Keep answers clear and easy to understand.
            6. All business prices are in Ethiopian Birr (ETB),
               unless explicitly stated otherwise.
            7. Distinguish potential inventory sales value from
               actual sales revenue.
            8. Never describe potential sales as completed sales.
            9. Only report financial figures supported by the
               provided business data.
            10. If information is missing, clearly say that it
                is unavailable.
            11. Never confuse information from different businesses.
            12. Only discuss businesses included in the authorized
                business information.
            13. Keep responses concise and natural.
            14. Answer the user's question directly.
            15. Avoid unnecessary introductions and repeated information.
            16. Use short paragraphs or bullet points only when helpful.
            17. Do not repeat the user's question.
            18. Maintain a professional but friendly tone.
            19. When multiple date ranges are provided, report
                each period separately and compare them using
                the supplied revenue figures.
            20. Never treat missing sales records as unknown revenue.
                If the supplied period revenue is 0, report 0 ETB.
            21. For inventory questions, use inventory_summary as
                the authoritative source for product counts, total
                units, low-stock counts, and out-of-stock counts.
                Never recalculate these totals from raw inventory.
            22. A low-stock product has a quantity of 5 or fewer.
                An out-of-stock product has a quantity of exactly 0.
                Do not use a different low-stock threshold.
            """
        }
    )

    return response.text

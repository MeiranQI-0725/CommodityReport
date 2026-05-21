#!/usr/bin/env python3
import argparse
import os
import re
import smtplib
from datetime import datetime
from email.header import Header
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "output"

load_dotenv(BASE_DIR / ".env")


def parse_args():
    parser = argparse.ArgumentParser(description="Send CommodityReport by email.")
    parser.add_argument(
        "--date",
        type=str,
        default=datetime.now().strftime("%Y%m%d"),
        help="Report date in YYYYMMDD format, e.g. 20260519."
    )
    parser.add_argument(
        "--to",
        type=str,
        default="",
        help="Recipient email address. Multiple addresses can be separated by commas."
    )
    return parser.parse_args()


def split_recipients(raw: str):
    recipients = [x.strip() for x in raw.split(",") if x.strip()]
    return recipients


def is_valid_email(email: str):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return re.match(pattern, email) is not None


def get_recipients(to_arg: str):
    raw = to_arg.strip() or os.getenv("DEFAULT_MAIL_TO", "").strip()

    if not raw:
        raise ValueError(
            "未指定收件人邮箱。请使用 --to someone@example.com，"
            "或在 .env 中设置 DEFAULT_MAIL_TO。"
        )

    recipients = split_recipients(raw)

    invalid = [x for x in recipients if not is_valid_email(x)]
    if invalid:
        raise ValueError(f"以下邮箱格式不正确：{', '.join(invalid)}")

    return recipients


def read_text_file(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"未找到简报文件：{path}")

    return path.read_text(encoding="utf-8")


def build_email(date: str, recipients):
    smtp_user = os.getenv("SMTP_USER", "").strip()
    mail_from_name = os.getenv("MAIL_FROM_NAME", "CommodityReport").strip()

    if not smtp_user:
        raise ValueError("请检查 .env 中是否填写 SMTP_USER。")

    report_path = OUTPUT_DIR / f"morning_brief_{date}.md"
    excel_path = OUTPUT_DIR / f"commodity_news_{date}.xlsx"

    report_text = read_text_file(report_path)

    msg = EmailMessage()
    msg["Subject"] = f"CommodityReport 每日金银商品简报 - {date}"
    msg["From"] = formataddr((str(Header(mail_from_name, "utf-8")), smtp_user))
    msg["To"] = ", ".join(recipients)

    msg.set_content(report_text, subtype="plain", charset="utf-8")

    if excel_path.exists():
        with excel_path.open("rb") as f:
            msg.add_attachment(
                f.read(),
                maintype="application",
                subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                filename=f"commodity_news_{date}.xlsx"
            )
    else:
        msg.set_content(
            report_text
            + "\n\n[系统提示] 本次未找到 Excel 附件，仅发送 Markdown 简报正文。",
            subtype="plain",
            charset="utf-8"
        )

    return msg


def send_email(msg: EmailMessage):
    smtp_server = os.getenv("SMTP_SERVER", "").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "465").strip())
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_password = os.getenv("SMTP_PASSWORD", "").strip()

    if not smtp_server or not smtp_user or not smtp_password:
        raise ValueError(
            "请检查 .env 中 SMTP_SERVER、SMTP_USER、SMTP_PASSWORD 是否填写完整。"
        )

    with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
        server.login(smtp_user, smtp_password)
        server.send_message(msg)


def main():
    args = parse_args()

    recipients = get_recipients(args.to)
    msg = build_email(args.date, recipients)
    send_email(msg)

    print(f"邮件发送完成：{args.date}")
    print(f"收件人：{', '.join(recipients)}")


if __name__ == "__main__":
    main()

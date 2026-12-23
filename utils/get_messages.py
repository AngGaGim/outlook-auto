import csv

import requests
import json

from bs4 import BeautifulSoup
from pandas import json_normalize
import pandas as pd

from utils.preprocess import remove_blockquote


def get_batch_mails(access_token, top=10, skip=10):
    # 定义请求参数
    endpoint = "https://graph.microsoft.com/v1.0/me/messages"
    params = {
        "$top": top,
        "$skip": skip
    }

    # 构造请求头
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    try:
        # 发送GET请求
        response = requests.get(endpoint, headers=headers, params=params)
        response.raise_for_status()  # 检查HTTP错误

        # 解析响应数据
        messages = response.json().get("value", [])
        # print(messages)
        # 打印邮件主题
        return messages

    except requests.exceptions.HTTPError as err:
        print(f"HTTP错误: {err}")
        if response.status_code == 401:
            print("Token可能已过期或权限不足")
        elif response.status_code == 403:
            print("缺少邮件读取权限 (Mail.Read)")
    except Exception as e:
        print(f"其他错误: {e}")


# 使用接口读取
def get_all_messages_by_api(access_token, top=10, skip=0, save=False):
    idx = 1
    all_messages = []
    conversation_dict = {}

    while True:
        # 获取邮件
        messages = get_batch_mails(access_token, top, skip)

        if not messages:  # 如果没有更多邮件，退出循环
            break

        for msg in messages:
            print(f"第{idx}条邮件")
            print(f"theme: {msg.get('subject', '无主题')}")
            print(f"sentDateTime: {msg.get('sentDateTime')}")
            conv_id = msg["conversationId"]
            print(f"conv_id: {conv_id}")
            if conv_id not in conversation_dict:
                conversation_dict[conv_id] = []
            conversation_dict[conv_id].append(msg)
            all_messages.append(msg)

            if save:
                # 将每条邮件逐条写入到本地文件
                with open('emails.json', 'a', encoding='utf-8') as f:  # 'a'模式为追加写入
                    json.dump(msg, f, ensure_ascii=False)
                    f.write('\n')  # 每条邮件之间换行，以便于读取
            idx += 1

        # 更新跳过的邮件数量
        skip += top  # 每次增加10，以便获取下一页
    return all_messages, conversation_dict


def get_all_messages_by_file(json_file):
    """读取邮件JSON并返回对话分组字典"""
    idx = 1
    conversation_dict = {}
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    msg = json.loads(line)
                    conv_id = msg.get("conversationId")
                    print(f"{idx} conv_id: {conv_id}")
                    if conv_id:
                        conversation_dict.setdefault(conv_id, []).append(msg)
                    idx += 1
                except json.JSONDecodeError as e:
                    print(f"JSON解析错误: {str(e)}")
    except FileNotFoundError:
        print("文件不存在")
    return conversation_dict


def convert_to_dataframe(conversation_dict, save=False):
    """将对话字典转为结构化DataFrame（含内容清洗和排序）
    """
    columns = ['conversationId', 'subject', 'sentDateTime', 'senderEmail', 'senderName', 'content', 'toRecipients',
               'turns','bodyPreview','html'
               ]

    # todo：待修复：bodyPreview中的内容会自动存入新的一行中
    all_messages = []
    for conv_id, messages in conversation_dict.items():
        # 按发送时间排序（参考）
        sorted_messages = sorted(messages,
                                 key=lambda x: pd.to_datetime(x.get("sentDateTime")),
                                 reverse=False)

        for msg in sorted_messages:
            sent_datetime_utc = msg.get("sentDateTime")
            sent_datetime = pd.to_datetime(sent_datetime_utc, utc=True)
            sent_datetime_beijing = sent_datetime.tz_convert('Asia/Shanghai')
            print(sent_datetime_utc,sent_datetime_beijing)

            # body_html = msg.get("body", {}).get("content", "")
            # html = remove_blockquote(body_html)
            # bodyPreview = (BeautifulSoup(html, "html.parser")
            #                              .get_text(separator="\n", strip=True)
            #                              .replace('"', "'")  # 替换双引号为单引号
            #                              .replace('\r\n', '\n')  # 统一换行符
            #                              )

            # 核心字段提取（含安全访问）
            base_data = {"conversationId": conv_id, "subject": msg.get("subject", "无主题"),
                         "sentDateTime": sent_datetime_beijing,
                         "senderEmail": msg.get("sender", {}).get("emailAddress", {}).get("address"),
                         "senderName": msg.get("sender", {}).get("emailAddress", {}).get("name"),
                         # 'html':html,
                         'html':msg.get("body", {}).get("content", ""),
                         "content": msg.get("bodyPreview", ""), # 内容预览
                         # "bodyPreview": bodyPreview,  # html转文本，该字段可能用不上

                         "bodyPreview": (BeautifulSoup(msg.get("body", {}).get("content", ""), "html.parser")
                                         .get_text(separator="\n", strip=True)
                                         .replace('"', "'")  # 替换双引号为单引号
                                         .replace('\r\n', '\n')  # 统一换行符
                                         ),
                        # 'origin_html': body_html,
                        "toRecipients": ", ".join(
                    [recipient["emailAddress"]["address"]
                     for recipient in msg.get("toRecipients", [])
                     if recipient.get("emailAddress")]
                )}

            # 处理收件人列表（参考）
            all_messages.append(base_data)

    # 创建DataFrame（参考）
    # df = json_normalize(all_messages, sep="_")

    df = pd.DataFrame(all_messages, columns=columns)
    # 按对话ID和时间排序（参考）
    df.sort_values(by=["conversationId", "sentDateTime"], inplace=True)
    df["turns"] = df.groupby("conversationId").cumcount()  #

    if save:
        file_path = r'data/emails.csv'
        df.to_csv(file_path,
                  index=False,
                  encoding='utf-8-sig',
                  quoting=csv.QUOTE_ALL,  # 强制所有字段用引号包裹
                  escapechar='\\',  # 转义特殊字符
                  columns=columns)
    return df,file_path

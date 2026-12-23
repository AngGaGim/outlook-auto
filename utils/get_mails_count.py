import requests


'''
获取邮件数量
'''

def get_mails_count(token,skip):
    total_count = skip
    headers = {"Authorization": f"Bearer {token}"}
    url = f"https://graph.microsoft.com/v1.0/me/messages?%24count=true&%24top=10&%24skip={skip}"

    while url:
        response = requests.get(url, headers=headers)
        data = response.json()
        count = len(data.get("value", []))
        url = data.get("@odata.nextLink")  # 处理分页
        print(f"next_page: {url}")
        total_count += count
    print(f"总邮件数: {total_count}")


if __name__ == "__main__":
    import os

    get_mails_count(os.environ["OUTLOOK_ACCESS_TOKEN"], skip=10)

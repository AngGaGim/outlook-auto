import requests
import json
import csv

from soupsieve.css_types import pickle_register

"""
个人账号测试和解析
"""
from utils.get_mails_count import get_mails_count
from utils.get_messages import get_batch_mails,get_all_messages_by_api,get_all_messages_by_file,convert_to_dataframe
from utils.preprocess import *
import pandas as pd
pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)


# mails_count = get_mails_count(access_token, skip=10)

json_file = r"data/emails.json"
# 读取原始数据
conversation_dict = get_all_messages_by_file(json_file)
# 转换为结构化数据并保存
# df,file_path = convert_to_dataframe(conversation_dict,save=True)
# print(df.shape)

# 读取df，对邮件内容格式化
file_path = r"data/emails.csv"
origin_df = read_csv(file_path)
print(origin_df.shape)
# 保存原始数据
# to_excel(origin_df,sheet_name='origin')

# 过滤单条会话的内容
# filtered_df = origin_df.groupby('conversationId').filter(lambda x: len(x) >= 2)
# print(filtered_df.shape)
# to_excel(filtered_df,sheet_name='filter')

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redis工具模块 - 使用标准库实现
提供Redis连接和消息推送功能
"""

import socket
import json
import struct
from datetime import datetime
from typing import Dict, Any


class RedisUtils:
    def __init__(self, redis_config: dict):
        """
        初始化Redis工具
        :param redis_config: Redis配置
        """
        self.redis_config = redis_config
        self.socket = None

    def connect_redis(self):
        """连接Redis"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)
            self.socket.connect((self.redis_config['host'], self.redis_config['port']))

            # 发送AUTH命令
            auth_cmd = f"AUTH {self.redis_config['password']}\r\n".encode('utf-8')
            self.socket.send(auth_cmd)
            response = self.socket.recv(1024).decode('utf-8')
            if not response.startswith('+OK'):
                raise Exception(f"Redis认证失败: {response}")

            # 发送SELECT命令
            select_cmd = f"SELECT {self.redis_config['db']}\r\n".encode('utf-8')
            self.socket.send(select_cmd)
            response = self.socket.recv(1024).decode('utf-8')
            if not response.startswith('+OK'):
                raise Exception(f"Redis选择数据库失败: {response}")

            print(f"✅ Redis连接成功: {self.redis_config['host']}:{self.redis_config['port']}")
            return True

        except Exception as e:
            print(f"❌ Redis连接失败: {e}")
            return False

    def close_redis(self):
        """关闭Redis连接"""
        if self.socket:
            self.socket.close()
            print("Redis连接已关闭")

    def _send_redis_command(self, command: str) -> str:
        """发送Redis命令并获取响应"""
        try:
            self.socket.send(command.encode('utf-8'))
            response = self.socket.recv(4096).decode('utf-8')
            return response
        except Exception as e:
            print(f"❌ Redis命令执行失败: {e}")
            return None

    def _escape_redis_string(self, s: str) -> str:
        """转义Redis字符串中的特殊字符"""
        # 替换引号和反斜杠
        s = s.replace('\\', '\\\\')
        s = s.replace('"', '\\"')
        return s

    def _parse_redis_response(self, response: str) -> str:
        """解析Redis响应，提取消息ID"""
        try:
            lines = response.strip().split('\r\n')
            if len(lines) >= 2:
                # 第一行是长度，第二行是消息ID
                message_id = lines[1]
                if '-' in message_id:  # 确认是有效的消息ID格式
                    return message_id
            return None
        except Exception as e:
            print(f"解析Redis响应失败: {e}")
            return None

    def push_to_stream(self, stream_key: str, message_type: str, data: Dict[str, Any]) -> str:
        """
        推送消息到Redis Stream
        :param stream_key: 流名称
        :param message_type: 消息类型
        :param data: 消息数据
        :return: 消息ID
        """
        if not self.socket:
            print("Redis未连接")
            return None

        try:
            # 直接推送完整的benchmark_event数据，不需要包装
            # 构造XADD命令 - 直接推送JSON数据
            json_data = json.dumps(data, ensure_ascii=False)
            escaped_data = self._escape_redis_string(json_data)

            # 使用简单的字段名，避免复杂的嵌套结构
            xadd_cmd = f"XADD {stream_key} * data \"{escaped_data}\"\r\n"

            print(f"发送Redis命令: {xadd_cmd.strip()}")
            response = self._send_redis_command(xadd_cmd)

            if response:
                # 解析响应获取消息ID
                message_id = self._parse_redis_response(response)
                if message_id:
                    print(f"✅ 成功推送消息到Redis: {message_id}")
                    return message_id
                else:
                    print(f"❌ 推送Redis失败，无法解析消息ID: {response}")
                    return None
            else:
                print("❌ 推送Redis失败，无响应")
                return None

        except Exception as e:
            print(f"❌ 推送Redis失败: {e}")
            return None

    def push_error_to_stream(self, error_data: Dict[str, Any]) -> str:
        """
        推送错误信息到Redis Stream
        :param error_data: 错误数据
        :return: 消息ID
        """
        return self.push_to_stream('clus_bench_stream', 'ib_switch_error', error_data)

    def push_test_result_to_stream(self, test_data: Dict[str, Any]) -> str:
        """
        推送测试结果到Redis Stream
        :param test_data: 测试数据
        :return: 消息ID
        """
        return self.push_to_stream('clus_bench_stream', 'ib_switch_test_result', test_data)


# 修改为管理节点的Redis配置
DEFAULT_REDIS_CONFIG = {
    'host': '172.16.0.14',  # 管理节点IP
    'port': 6379,
    'password': 'Gridview@123',
    'db': 15
}

# 全局Redis工具实例
redis_utils = RedisUtils(DEFAULT_REDIS_CONFIG)
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交换机日志解析工具
通过数字参数处理对应的日志文件
使用方法: python gv_ib_switch_parser.py <step> [-f <文件名> | -d <目录名>] [-d <device>]
示例: python gv_ib_switch_parser.py 1 -f /path/to/logs/ -d ib
"""

import os
import sys
import re
import time
import uuid
import json
import socket
from datetime import datetime
from typing import Optional, Dict, Any, Iterable

# 数字 -> 实际文件名
LOG_FILE_MAPPING = {
    1: "a1.out",
    2: "a2.out",
    3: "a3.out",
    4: "a4.out",
    5: "a5.out",
    6: "a6.out",
    7: "a7.out",
    8: "a8.out",
    9: "a9.out",
    10: "a10.out"
}

BENCHMARK_MAPPING = {
    1: "ib_switch_basic_check",  # 前置检查
    2: "ib_switch_info_collect",  # 版卡信息收集
    3: "ib_nic_network_config",  # 直通模块信息收集
    4: "ib_nic_error_check",  # 直通模块信息检查
    5: "ib_pod_error_check",  # 交换机模块信息检查
    6: "ib_bandwidth_test",  # 最大带宽测试
    7: "ib_alltoall_test",  # alltoall打流
    8: "ib_all_reduce_perf",  # all_reduce_perf测试
    9: "ib_stability_test",  # 稳定性测试
    10: "ib_snake_perf_test"  # 蛇形打流
}

# 标准交换机映射
STD_BENCHMARK_MAPPING = {
    1: "std_switch_basic_check",  # 基础检查
    2: "std_switch_info_collect",  # 信息收集
    3: "std_nic_config_check",  # 配置检查
    4: "std_nic_error_check",  # 错误检查
    5: "std_snake_perf_test",  # 性能测试
    6: "std_perfquery_check",  # 稳定性测试
}


class SwitchLogParser:
    def __init__(self, device_type="ib", sn_number=None):
        """
        初始化解析器
        :param device_type: 设备类型 ("ib" 或 "std")
        :param sn_number: 交换机SN号 (必填)
        """
        if sn_number is None:
            raise ValueError("SN号是必填参数")

        self.device_type = device_type
        self.sn_number = sn_number
        self.benchmark_mapping = BENCHMARK_MAPPING if device_type == "ib" else STD_BENCHMARK_MAPPING
        self.sent_start_events = set()

    def get_log_file_path(self, number: int, log_path: str = None) -> str:
        """
        根据数字获取对应的日志文件路径
        :param number: 日志文件数字
        :param log_path: 日志文件路径或目录，默认为当前目录
        :return: 日志文件路径
        """
        if log_path is None:
            log_path = os.getcwd()

        # 检查log_path是文件还是目录
        if os.path.isfile(log_path):
            # 如果直接传入了文件路径，直接返回，不进行任何拼接
            return log_path
        elif os.path.isdir(log_path):
            # 如果是目录，从映射中获取实际文件名
            if number not in LOG_FILE_MAPPING:
                raise ValueError(f"不支持的数字: {number}，支持的数字: {list(LOG_FILE_MAPPING.keys())}")

            filename = LOG_FILE_MAPPING[number]
            return os.path.join(log_path, filename)
        else:
            raise ValueError(f"路径不存在: {log_path}")

    def print_error_info(self, error_info: dict):
        """打印异常信息"""
        print("=" * 50)
        print("解析到的异常信息:")
        print(f"  UUID: {error_info['uuid']}")
        print(f"  错误类型: {error_info['error_type']}")
        print(f"  错误描述: {error_info['error_desc']}")
        print(f"  日志文件: {error_info['log_name']}")
        print(f"  创建时间: {error_info['create_time']}")
        print("=" * 50)

    def process_log_by_number(self, number: int, log_dir: str = None):
        """
        根据数字处理对应的日志文件
        :param number: 日志文件数字
        :param log_dir: 日志目录
        """
        log_file_path = self.get_log_file_path(number, log_dir)
        print(f"处理日志文件: {log_file_path}")
        print(f"设备类型: {self.device_type}")

        if self.device_type == "ib":
            # IB交换机解析逻辑
            self._process_ib_log_by_number(number, log_file_path)
        else:
            # 标准交换机解析逻辑
            self._process_std_log_by_number(number, log_file_path)

    def _process_ib_log_by_number(self, number: int, log_file_path: str):
        """IB交换机日志解析逻辑"""
        # 根据数字调用对应的解析方法
        if number == 1:
            self.process_ib_log_by_number_1(log_file_path, number)
        elif number == 2:
            self.process_ib_log_by_number_2(log_file_path, number)
        elif number == 3:
            self.process_ib_log_by_number_3(log_file_path, number)
        elif number == 4:
            self.process_ib_log_by_number_4(log_file_path, number)
        elif number == 5:
            self.process_ib_log_by_number_5(log_file_path, number)
        elif number == 6:
            self.process_ib_log_by_number_6(log_file_path, number)
        elif number == 7:
            self.process_ib_log_by_number_7(log_file_path, number)
        elif number == 8:
            self.process_ib_log_by_number_8(log_file_path, number)
        elif number == 9:
            self.process_ib_log_by_number_9(log_file_path, number)
        elif number == 10:
            self.process_ib_log_by_number_10(log_file_path, number)
        else:
            print(f"不支持的日志文件数字: {number}")

    def _process_std_log_by_number(self, number: int, log_file_path: str):
        """标准交换机日志解析逻辑"""
        # 根据数字调用对应的解析方法
        if number == 1:
            self.process_std_log_by_number_1(log_file_path, number)
        elif number == 2:
            self.process_std_log_by_number_2(log_file_path, number)
        elif number == 3:
            self.process_std_log_by_number_3(log_file_path, number)
        elif number == 4:
            self.process_std_log_by_number_4(log_file_path, number)
        elif number == 5:
            self.process_std_log_by_number_5(log_file_path, number)
        elif number == 6:
            self.process_std_log_by_number_6(log_file_path, number)
        else:
            print(f"不支持的标准交换机日志文件数字: {number}")


    def process_ib_log_by_number_1(self, log_file_path: str, number: int = 1):
        """解析1.out文件 - 基础信息和错误检查"""
        print("解析1.out文件 - 基础信息和错误检查")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        ScopeType = "ib_switch"
        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找以Error结尾的异常
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含逗号
            if ',' in line:
                # 提取第一个逗号前的内容
                first_part = line.split(',')[0].strip()

                # 检查是否以Error结尾
                if first_part.endswith('Error'):
                    print(f"发现异常行: '{line}'")

                    # 解析异常信息
                    error_info = self.parse_error_line(line, log_file_path, ScopeType)
                    if error_info:
                        errors.append(error_info)
                        self.print_error_info(error_info)

        # 直接推送错误信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid']
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "ib_switch_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_2(self, log_file_path: str, number: int = 2):
        """解析2.out文件 - 端口检查，提取IB交换机基础信息"""
        print("解析2.out文件 - IB交换机基础信息")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            link_quality_metrics = self.parse_link_quality_metrics(content.splitlines())

            # 解析IB交换机基础信息
            switch_info = self.parse_switch_info(content)
            if switch_info:
                # 组装交换机信息结果
                result_data = {
                    "MACAddress": switch_info.get('MACAddress', ''),
                    "chip_sn": switch_info.get('chip_sn', ''),
                    "fwVersion": switch_info.get('fwVersion', ''),
                    "guid": switch_info.get('guid', ''),
                    "chip_id": switch_info.get('chip_id', ''),
                    "board_sn": switch_info.get('board_sn', ''),
                    "leftIBPTBoard_sn": switch_info.get('leftIBPTBoard_sn', ''),
                    "rightIBPTBoard_sn": switch_info.get('rightIBPTBoard_sn', ''),
                    "board_port_cpld": switch_info.get('board_port_cpld', ''),
                    "board_power_cpld": switch_info.get('board_power_cpld', ''),
                    "left_port_cpld": switch_info.get('left_port_cpld', ''),
                    "left_power_cpld": switch_info.get('left_power_cpld', ''),
                    "right_port_cpld": switch_info.get('right_port_cpld', ''),
                    "right_power_cpld": switch_info.get('right_power_cpld', ''),
                    "LogFile": log_file_path,  # 使用完整文件路径
                    "ScopeType": "ib_switch",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4())
                }

                # 推送到Redis
                self.push_to_redis(log_file_name, 0, "IB交换机基础信息获取成功", "", result_data, "ib_switch_info",
                                   unified_task_id, step=number)

        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_3(self, log_file_path: str, number: int = 3):
        """解析3.out文件 - 网络配置，提取天龙chipid和guid信息"""
        print("解析3.out文件 - 天龙chipid和guid信息")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            link_quality_metrics = self.parse_link_quality_metrics(content.splitlines())

            # 解析天龙chipid和guid信息
            chipid_info = self.parse_nic_info(content, 'chipid')
            guid_info = self.parse_nic_info(content, 'guid')

            if chipid_info and guid_info:
                # 将信息按节点和网卡分组推送
                success_count = 0
                total_count = 0

                for key, chipid_value in chipid_info.items():
                    # 解析key格式: 172.16.100.77_shca_1_chipid
                    parts = key.split('_')
                    if len(parts) >= 3:
                        node_ip = parts[0]
                        nic_no = f"{parts[1]}_{parts[2]}"  # shca_1

                        # 查找对应的guid
                        guid_key = f"{node_ip}_{nic_no}_guid"
                        guid_value = guid_info.get(guid_key, '')

                        # 组装单个网卡的信息
                        result_data = {
                            "node_ip": node_ip,
                            "nic_no": nic_no,
                            "chipid_info": chipid_value,
                            "guid_info": guid_value,
                            "LogFile": log_file_path,  # 使用完整文件路径
                            "ScopeType": "ib_nic",
                            "CreateTime": datetime.now().isoformat(),
                            "UUID": str(uuid.uuid4())
                        }

                        # 推送到Redis
                        if self.push_to_redis(log_file_name, 0, "天龙网卡信息获取成功", "", result_data,
                                              "ib_nic_network", unified_task_id, step=number):
                            success_count += 1

                        total_count += 1

                print(f"✅ 成功推送 {success_count}/{total_count} 条网卡信息到管理节点Redis")

        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_4(self, log_file_path: str, number: int = 4):
        """解析4.out文件 - 检查异常并推送"""
        print("解析4.out文件 - 检查异常并推送")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        scopeType = "ib_nic"
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找错误信息
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 查找上一行，解析节点IP和网卡信息
                node_ip = ""
                nic_no = ""
                if i > 0:
                    prev_line = lines[i - 1].strip()
                    if prev_line.startswith('- ') and ' -> ' in prev_line:
                        # 解析格式: - 172.16.100.87_shca_1_QP1Dropped -> 0
                        key_value = prev_line[2:]  # 去掉 "- "
                        if ' -> ' in key_value:
                            key = key_value.split(' -> ')[0].strip()
                            # 解析节点IP和网卡号
                            parts = key.split('_')
                            if len(parts) >= 3:
                                node_ip = parts[0]  # 172.16.100.87
                                # 修正：获取完整的网卡标识符，包括角标
                                # 例如：从 "172.16.100.87_shca_1_QP1Dropped" 提取 "shca_1"
                                nic_no = f"{parts[1]}_{parts[2]}"  # shca_1

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 添加节点IP和网卡信息
                    error_info['node_ip'] = node_ip
                    error_info['nic_no'] = nic_no
                    errors.append(error_info)
                    self.print_error_info(error_info)

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "node_ip": error_info.get('node_ip', ''),
                    "nic_no": error_info.get('nic_no', '')
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "ib_nic_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_5(self, log_file_path: str, number: int = 5):
        """解析5.out文件 - 端口异常检查"""
        print("解析5.out文件 - 端口异常检查")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        scopeType = "ib_pod"
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找错误信息
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 解析端口号（pod）
                pod = ""
                # 从错误信息中提取端口号，例如：
                # "SwRawBerError, check sw raw_ber, P[17] raw_ber: 期望->小于0.01，实际->NAN, failed"
                # "SwPerfqueryError, check sw perfquery, sw P[75]: 期望->0，实际->PortXmitDiscards:................4130, failed"

                # 查找 P[数字] 模式
                pod_match = re.search(r'P\[(\d+)\]', line)
                if pod_match:
                    pod = pod_match.group(1)
                else:
                    # 如果没有找到 P[数字] 模式，尝试查找其他模式
                    pod_match = re.search(r'sw P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 添加端口号信息
                    error_info['pod'] = pod
                    errors.append(error_info)
                    self.print_error_info(error_info)

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "pod": error_info.get('pod', '')
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "ib_pod_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_6(self, log_file_path: str, number: int = 6, log_name: str = None):
        """解析6.out文件 - 最大带宽测试结果"""
        if log_name is None:
            log_name = os.path.basename(log_file_path)
        print(f"解析{log_name}文件 - 最大带宽测试结果")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        performance_data = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)

        # 遍历每一行，查找错误信息和性能数据
        current_node_ip = ""
        current_nic = ""
        current_bytes = []
        current_iterations = []
        current_bw_average = []
        in_performance_section = False

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑
            if "test_write_max_bandwidth" in line:
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)

                    # 检查结尾状态 - 使用更宽松的匹配
                    line_clean = line.strip()
                    if 'start' in line_clean:
                        step_start_time = timestamp
                        print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line_clean or 'succeed' in line_clean:
                        step_end_time = timestamp
                        print(f"发现测试结束时间: {step_end_time}")
                        print(f"原始行内容: '{line}'")  # 添加调试信息

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "ib_test"  # 默认为测试异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为网卡性能异常（包含MaxBandwidthError等）
                if "MaxBandwidthError" in line or "shca_" in line:
                    # 根据具体错误类型确定scopeType
                    if "MaxBandwidthError" in line:
                        scopeType = "ib_test"  # 带宽测试异常
                    elif "CaPerfqueryError" in line:
                        scopeType = "ib_nic"  # 网卡查询异常
                    else:
                        scopeType = "ib_test"  # 默认为测试异常

                    # 解析节点IP和网卡信息
                    # 例如：MaxBandwidthError, 172.16.100.77: shca_1->shca_2 点对点测试网卡性能不符合要求
                    # 或者：CaPerfqueryError, check ca perfquery, 172.16.100.75 shca_1: 期望->0，实际->PortRcvErrors:...................12, failed

                    # 查找IP地址
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)

                    # 查找网卡信息 - 支持两种格式
                    # 格式1: shca_1->shca_2 (点对点测试) - 解析两个网卡
                    nic_match = re.search(r'(shca_\d+)->(shca_\d+)', line)
                    if nic_match:
                        # 两个网卡都解析出来，用逗号分隔
                        nic_no = f"{nic_match.group(1)},{nic_match.group(2)}"  # shca_1,shca_2
                    else:
                        # 格式2: 172.16.100.75 shca_1: (单网卡测试) - 只解析一个网卡
                        nic_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+(shca_\d+):', line)
                        if nic_match:
                            nic_no = nic_match.group(2)  # shca_1

                # 判断是否为端口异常（包含P[数字]格式）
                elif "P[" in line:
                    scopeType = "ib_pod"
                    # 解析端口号（pod）
                    # 例如：SwPerfqueryError, check sw perfquery, sw P[75]: 期望->0，实际->PortXmitDiscards:................4130, failed

                    # 查找 P[数字] 模式
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "ib_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_nic":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 检查是否是新节点的开始（IP地址行）
            elif re.match(r'^\d+\.\d+\.\d+\.\d+:', line):
                # 保存之前的性能数据
                if current_node_ip and current_nic and current_bytes:
                    performance_data.append({
                        'node_ip': current_node_ip,
                        'nic': current_nic,
                        'bytes': current_bytes.copy(),
                        'iterations': current_iterations.copy(),
                        'bw_average': current_bw_average.copy()
                    })

                # 开始新的节点数据
                current_node_ip = line.split(':')[0]
                current_nic = ""
                current_bytes = []
                current_iterations = []
                current_bw_average = []
                in_performance_section = False

            # 检查是否找到网卡信息
            elif "Device" in line and "shca_" in line:
                nic_match = re.search(r'shca_\d+', line)
                if nic_match:
                    current_nic = nic_match.group(0)

            # 检查是否进入性能数据部分
            elif "#bytes" in line and "#iterations" in line and "BW average" in line:
                in_performance_section = True

            # 解析性能数据行
            elif in_performance_section and re.match(r'^\d+\s+\d+\s+', line):
                parts = line.split()
                if len(parts) >= 4:
                    current_bytes.append(int(parts[0]))
                    current_iterations.append(int(parts[1]))
                    current_bw_average.append(float(parts[3]))

        # 保存最后一个节点的性能数据
        if current_node_ip and current_nic and current_bytes:
            performance_data.append({
                'node_ip': current_node_ip,
                'nic': current_nic,
                'bytes': current_bytes.copy(),
                'iterations': current_iterations.copy(),
                'bw_average': current_bw_average.copy()
            })

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }

                # 根据scopeType添加不同的字段和stream_key
                if error_info['scope_type'] == "ib_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_test_error"
                elif error_info['scope_type'] == "ib_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "ib_pod_error"
                elif error_info['scope_type'] == "ib_nic":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_nic_error"
                else:
                    # 默认情况
                    stream_key = "ib_test_error"

                if self.push_to_redis(log_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_name} 未发现异常信息")

        # 推送性能数据到Redis（包含温度信息）
        # 注意：无论是否有异常信息，都需要推送性能数据（或空模板）
        print(f"调试：准备推送性能数据，performance_data长度={len(performance_data)}")
        if performance_data:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(performance_data)} 组性能数据")
            print("\n=== 推送性能数据到管理节点Redis ===")
            success_count = 0

            # 将所有性能数据合并到一个结果中
            result_data = {
                "benchmark": "ib_test",
                "stepStart": step_start_time if step_start_time else "1",  # 使用识别到的时间或默认值
                "stepEnd": step_end_time if step_end_time else "2",  # 使用识别到的时间或默认值
                "bw_unit": "Gb/sec",  # 添加带宽单位
                "LogFile": log_file_path,
                "ScopeType": "ib_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "performance_data": []  # 新增性能数据数组
            }

            # 将每个性能数据添加到performance_data数组中（统一使用'node'字段）
            for perf_data in performance_data:
                performance_item = {
                    "node": perf_data.get('node_ip', perf_data.get('node', '')),
                    "nic": perf_data['nic'],
                    "bytes": perf_data['bytes'],
                    "iterations": perf_data['iterations'],
                    "bw_average": perf_data['bw_average']
                }
                result_data["performance_data"].append(performance_item)

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_name, 0, "最大带宽测试数据获取成功", "", result_data, "ib_nic_performance",
                                  unified_task_id, step=number):
                success_count += 1

            print(f"✅ 成功推送 {success_count}/1 组性能数据到管理节点Redis")
        else:
            # 即使没有性能数据，也推送一个空数据模板
            print(f"\n[第{number}步] 日志文件 {log_name} 未发现性能数据，准备推送空数据模板")
            print(f"[第{number}步] 调试：performance_data为空，准备推送空模板")
            print("\n=== 推送空性能数据模板到管理节点Redis ===")
            
            try:
                result_data = {
                    "benchmark": "ib_test",
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2",
                    "bw_unit": "Gb/sec",
                    "LogFile": log_file_path,
                    "ScopeType": "ib_test",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4()),
                    "performance_data": []  # 空数组
                }
                
                # 即使没有性能数据，也要添加温度信息（如果有的话）
                self.add_temperature_to_result(result_data, temperature_data)
                
                if self.push_to_redis(log_name, 0, "最大带宽测试数据获取成功（无数据）", "", result_data, "ib_nic_performance",
                                      unified_task_id, step=number):
                    print(f"[第{number}步] ✅ 成功推送空性能数据模板到管理节点Redis")
                else:
                    print(f"[第{number}步] ❌ 推送空性能数据模板失败")
            except Exception as e:
                print(f"[第{number}步] ❌ 推送空性能数据模板时发生异常: {e}")
                import traceback
                traceback.print_exc()

        self.push_link_quality_metrics(log_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_7(self, log_file_path: str, number: int = 7, log_name: str = None):
        """解析7.log文件 - alltoall延迟测试结果（包含all_to_all_all_size测试数据）"""
        if log_name is None:
            log_name = os.path.basename(log_file_path)
        print(f"解析{log_name}文件 - alltoall延迟测试结果")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")

        link_quality_metrics = self.parse_link_quality_metrics(lines)
        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)

        # 遍历每一行，查找错误信息和性能数据
        current_node_ips = set()  # 使用set去重
        current_nics = set()  # 使用set去重
        current_sizes = []
        current_latencies = []
        in_performance_section = False

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑
            if "all_to_all_all_size" in line:
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)

                    # 检查结尾状态
                    if 'start' in line:
                        if not step_start_time:  # 只记录第一个开始时间
                            step_start_time = timestamp
                            print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line or 'succeed' in line:
                        step_end_time = timestamp  # 记录最后一个结束时间
                        print(f"发现测试结束时间: {step_end_time}")

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "ib_test"  # 默认为测试异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]格式）- 优先判断
                if "P[" in line:
                    scopeType = "ib_pod"
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)
                
                # 判断是否为网卡性能异常（包含MaxBandwidthError、shca_等）
                elif "MaxBandwidthError" in line or "shca_" in line:
                    scopeType = "ib_test"  # 测试异常
                    
                    # 解析节点IP和网卡信息
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)
                        current_node_ips.add(node_ip)

                    # 查找网卡信息
                    nic_match = re.search(r'(shca_\d+)->(shca_\d+)', line)
                    if nic_match:
                        nic_no = f"{nic_match.group(1)},{nic_match.group(2)}"
                        current_nics.add(nic_match.group(1))
                        current_nics.add(nic_match.group(2))
                    else:
                        nic_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+(shca_\d+):', line)
                        if nic_match:
                            nic_no = nic_match.group(2)
                            current_nics.add(nic_match.group(2))

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "ib_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_nic":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 检查是否进入性能数据部分（MPI延迟测试）
            elif "OSU MPI All-to-All Personalized Exchange Latency Test" in line:
                in_performance_section = True
                print("✅ 进入性能测试区域: OSU MPI All-to-All Personalized Exchange Latency Test")

            # 解析性能数据行（延迟测试数据）
            # 检查是否在性能区域，且是数据行（以数字开头，不是注释行）
            elif in_performance_section and not line.startswith('#') and re.match(r'^\d+', line):
                parts = line.split()
                if len(parts) >= 2:  # 至少需要两个字段
                    try:
                        size_val = int(parts[0])
                        latency_val = float(parts[1])
                        # 验证：size应该是正整数，latency应该是正数
                        if size_val > 0 and latency_val >= 0:
                            current_sizes.append(size_val)
                            current_latencies.append(latency_val)
                            print(f"解析延迟数据: size={size_val}, latency={latency_val} us")
                    except (ValueError, IndexError):
                        pass  # 不是数据行，忽略

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }

                # 根据scopeType添加不同的字段和stream_key
                if error_info['scope_type'] == "ib_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_test_error"
                elif error_info['scope_type'] == "ib_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "ib_pod_error"
                elif error_info['scope_type'] == "ib_nic":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_nic_error"
                else:
                    stream_key = "ib_test_error"

                if self.push_to_redis(log_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_name} 未发现异常信息")

        # 推送性能数据到Redis（包含温度信息）
        # 注意：无论是否有异常信息，都需要推送性能数据（或空模板）
        print(f"调试：准备推送性能数据，current_sizes长度={len(current_sizes)}, current_latencies长度={len(current_latencies)}")
        if current_sizes and current_latencies:
            print(f"\n日志文件 {log_name} 处理完成，发现延迟测试数据")
            print("\n=== 推送延迟测试数据到管理节点Redis ===")

            # 安全地处理空集合
            node_ips_list = list(current_node_ips) if current_node_ips else []
            nics_list = list(current_nics) if current_nics else []

            result_data = {
                "avg_latency": current_latencies,
                "unit": "us",
                "node_ip": node_ips_list,
                "size": current_sizes,
                "nic": nics_list,
                "LogFile": log_file_path,
                "ScopeType": "ib_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2"
            }

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_name, 0, "ALLTOALL聚合测试数据获取成功", "", result_data, "ib_test_performance",
                                  unified_task_id, step=number):
                print("✅ 成功推送延迟测试数据到管理节点Redis")
            else:
                print("❌ 推送延迟测试数据失败")
        else:
            # 即使没有延迟测试数据，也推送一个空数据模板
            print(f"\n[第{number}步] 日志文件 {log_name} 未发现延迟测试数据，准备推送空数据模板")
            print(f"[第{number}步] 调试信息: current_sizes={current_sizes}, current_latencies={current_latencies}")
            print("\n=== 推送空延迟测试数据模板到管理节点Redis ===")
            
            try:
                node_ips_list = list(current_node_ips) if current_node_ips else []
                nics_list = list(current_nics) if current_nics else []
                
                result_data = {
                    "avg_latency": [],
                    "unit": "us",
                    "node_ip": node_ips_list,
                    "size": [],
                    "nic": nics_list,
                    "LogFile": log_file_path,
                    "ScopeType": "ib_test",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4()),
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }
                
                # 使用公用方法添加温度信息
                self.add_temperature_to_result(result_data, temperature_data)
                
                if self.push_to_redis(log_name, 0, "ALLTOALL聚合测试数据获取成功（无数据）", "", result_data, "ib_test_performance",
                                      unified_task_id, step=number):
                    print(f"[第{number}步] ✅ 成功推送空延迟测试数据模板到管理节点Redis")
                else:
                    print(f"[第{number}步] ❌ 推送空延迟测试数据模板失败")
            except Exception as e:
                print(f"[第{number}步] ❌ 推送空延迟测试数据模板时发生异常: {e}")
                import traceback
                traceback.print_exc()

        self.push_link_quality_metrics(log_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_8(self, log_file_path: str, number: int = 8, log_name: str = None):
        """解析8.log文件 - all_reduce_perf性能测试结果"""
        if log_name is None:
            log_name = os.path.basename(log_file_path)
        print(f"解析{log_name}文件 - all_reduce_perf性能测试结果")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        performance_data = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")

        link_quality_metrics = self.parse_link_quality_metrics(lines)
        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)

        # 遍历每一行，查找错误信息和性能数据
        current_node_ip = "all_reduce_nodes"  # 默认节点标识，避免依赖IP地址行
        current_sizes = []
        current_out_busbws = []  # out-of-place busbw
        current_in_busbws = []  # in-place busbw
        in_performance_section = False
        performance_data = []
        test_type = ""  # "single_node" 或 "multi_node"
        has_detected_performance_data = False  # 标记是否已经检测到性能数据

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑
            if "test_one_node_all_reduce_perf" in line or "test_all_reduce_perf" in line:
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)

                    # 检查结尾状态
                    if 'start' in line:
                        if not step_start_time:  # 只记录第一个开始时间
                            step_start_time = timestamp
                            print(f"发现测试开始时间: {step_start_time}")
                        if "test_one_node_all_reduce_perf" in line:
                            test_type = "single_node"
                        elif "test_all_reduce_perf" in line:
                            test_type = "multi_node"
                    elif 'failed' in line or 'succeed' in line:
                        step_end_time = timestamp  # 记录最后一个结束时间
                        print(f"发现测试结束时间: {step_end_time}")

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "ib_test"  # 默认为测试异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]格式）- 优先判断
                if "P[" in line:
                    scopeType = "ib_pod"
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)
                
                # 判断是否为网卡性能异常（包含AllReducePerfBusbwError等）
                elif "AllReducePerfBusbwError" in line or "shca_" in line:
                    scopeType = "ib_test"  # 性能测试异常
                    
                    # 解析节点IP和网卡信息
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)

                    # 查找网卡信息
                    nic_match = re.search(r'(shca_\d+)->(shca_\d+)', line)
                    if nic_match:
                        nic_no = f"{nic_match.group(1)},{nic_match.group(2)}"
                    else:
                        nic_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+(shca_\d+):', line)
                        if nic_match:
                            nic_no = nic_match.group(2)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "ib_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_nic":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 检查是否是新节点的开始（IP地址行）
            elif re.match(r'^\d+\.\d+\.\d+\.\d+:', line):
                # 保存之前的性能数据（每个节点两组数据）
                if current_sizes and not has_detected_performance_data:  # 只在还没有检测到性能数据时保存
                    # 添加 out-of-place 数据组
                    performance_data.append({
                        'node': current_node_ip,
                        'out_busbw': current_out_busbws.copy(),
                        'size': current_sizes.copy()
                    })
                    # 添加 in-place 数据组
                    performance_data.append({
                        'node': current_node_ip,
                        'in_busbw': current_in_busbws.copy(),
                        'size': current_sizes.copy()
                    })
                    print(f"保存节点 {current_node_ip} 的性能数据: {len(current_sizes)} 条（out-of-place和in-place各一组）")

                # 开始新的节点数据
                current_node_ip = line.split(':')[0]
                current_sizes = []
                current_out_busbws = []
                current_in_busbws = []
                in_performance_section = False
                has_detected_performance_data = False
                print(f"发现新节点: {current_node_ip}")

            # 检查是否进入性能数据部分（all_reduce_perf格式）
            elif "#       size" in line and ("busbw" in line or "time" in line):
                in_performance_section = True
                print("✅ 进入性能测试区域: all_reduce_perf")

            # 解析性能数据行（all_reduce_perf格式）
            # 格式: size count type redop root time algbw busbw #wrong time algbw busbw #wrong
            # out-of-place: parts[5]=time, parts[6]=algbw, parts[7]=busbw
            # in-place: parts[9]=time, parts[10]=algbw, parts[11]=busbw
            # 增强的匹配逻辑：不依赖in_performance_section标志，直接识别性能数据格式
            elif (in_performance_section or re.match(r'^\s*\d+\s+\d+\s+\w+\s+\w+\s+\d+', line)) and not line.startswith('#'):
                parts = line.split()
                if len(parts) >= 12:  # 需要包含完整的 out-of-place 和 in-place 数据
                    try:
                        # 验证关键字段是否为数字
                        size_val = int(parts[0])
                        count_val = int(parts[1])
                        out_busbw_val = float(parts[7])  # out-of-place busbw在第8列（索引7）
                        in_busbw_val = float(parts[11])  # in-place busbw在第12列（索引11）
                        
                        current_sizes.append(size_val)
                        current_out_busbws.append(out_busbw_val)
                        current_in_busbws.append(in_busbw_val)
                        has_detected_performance_data = True
                        print(f"解析性能数据: size={size_val}, out_busbw={out_busbw_val} GB/s, in_busbw={in_busbw_val} GB/s")
                    except (ValueError, IndexError) as e:
                        print(f"解析性能数据失败: {line}, 错误: {e}")
                elif len(parts) >= 8:  # 只有 out-of-place 数据（兼容旧格式）
                    try:
                        size_val = int(parts[0])
                        out_busbw_val = float(parts[7])
                        current_sizes.append(size_val)
                        current_out_busbws.append(out_busbw_val)
                        current_in_busbws.append(0.0)  # 默认值
                        has_detected_performance_data = True
                        print(f"解析性能数据(仅out-of-place): size={size_val}, out_busbw={out_busbw_val} GB/s")
                    except (ValueError, IndexError) as e:
                        print(f"解析性能数据失败: {line}, 错误: {e}")

        # 保存最后一组性能数据（无论是否有IP地址行）
        if current_sizes:
            # 添加 out-of-place 数据组
            performance_data.append({
                'node': current_node_ip,
                'out_busbw': current_out_busbws.copy(),
                'size': current_sizes.copy()
            })
            # 添加 in-place 数据组
            performance_data.append({
                'node': current_node_ip,
                'in_busbw': current_in_busbws.copy(),
                'size': current_sizes.copy()
            })
            print(f"保存性能数据: {len(current_sizes)} 条（out-of-place和in-place各一组）")
            print(f"调试：out_busbw数据={current_out_busbws}")
            print(f"调试：in_busbw数据={current_in_busbws}")
            print(f"调试：size数据={current_sizes}")

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }

                # 根据scopeType添加不同的字段和stream_key
                if error_info['scope_type'] == "ib_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_test_error"
                elif error_info['scope_type'] == "ib_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "ib_pod_error"
                elif error_info['scope_type'] == "ib_nic":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_nic_error"
                else:
                    stream_key = "ib_test_error"

                if self.push_to_redis(log_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_name} 未发现异常信息")

        # 推送性能数据到Redis（包含温度信息）
        # 注意：无论是否有异常信息，都需要推送性能数据（或空模板）
        print(f"调试：准备推送性能数据，performance_data长度={len(performance_data)}")
        if performance_data:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(performance_data)} 组性能数据")
            print("\n=== 推送性能数据到管理节点Redis ===")

            result_data = {
                "benchmark": "ib_test",
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2",
                "LogFile": log_file_path,
                "ScopeType": "ib_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "performance_data": []
            }

            # 将每个性能数据添加到performance_data数组中
            for perf_data in performance_data:
                performance_item = {
                    "node": perf_data['node'],
                    "size": perf_data['size']
                }
                # 根据是否有 out_busbw 或 in_busbw 添加相应字段
                if 'out_busbw' in perf_data:
                    performance_item["out_busbw"] = perf_data['out_busbw']
                if 'in_busbw' in perf_data:
                    performance_item["in_busbw"] = perf_data['in_busbw']
                result_data["performance_data"].append(performance_item)

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_name, 0, "all_reduce_perf测试数据获取成功", "", result_data, "ib_test_performance",
                                  unified_task_id, step=number):
                print("✅ 成功推送性能数据到管理节点Redis")
            else:
                print("❌ 推送性能数据失败")
        else:
            # 即使没有性能数据，也推送一个空数据模板
            print(f"\n[第{number}步] 日志文件 {log_name} 未发现性能数据，准备推送空数据模板")
            print(f"[第{number}步] 调试：performance_data为空，准备推送空模板")
            print("\n=== 推送空性能数据模板到管理节点Redis ===")
            
            try:
                result_data = {
                    "benchmark": "ib_test",
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2",
                    "LogFile": log_file_path,
                    "ScopeType": "ib_test",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4()),
                    "performance_data": []
                }
                
                # 即使没有性能数据，也要添加温度信息（如果有的话）
                self.add_temperature_to_result(result_data, temperature_data)
                
                if self.push_to_redis(log_name, 0, "all_reduce_perf测试数据获取成功（无数据）", "", result_data, "ib_test_performance",
                                      unified_task_id, step=number):
                    print(f"[第{number}步] ✅ 成功推送空性能数据模板到管理节点Redis")
                else:
                    print(f"[第{number}步] ❌ 推送空性能数据模板失败")
            except Exception as e:
                print(f"[第{number}步] ❌ 推送空性能数据模板时发生异常: {e}")
                import traceback
                traceback.print_exc()

        self.push_link_quality_metrics(log_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_9(self, log_file_path: str, number: int = 9, log_name: str = None):
        """解析9.out文件 - 综合测试结果（包含计数器、性能、错误、误码率、温度等）"""
        if log_name is None:
            log_name = os.path.basename(log_file_path)
        print("解析9.out文件 - 综合测试结果")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")

        link_quality_metrics = self.parse_link_quality_metrics(lines)
        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)

        # 遍历每一行，查找错误信息和性能数据
        current_node_ips = set()  # 使用set去重
        performance_data = []  # 存储每个节点的性能数据
        current_node_ip = ""  # 当前正在解析的节点IP
        current_nic = ""  # 当前节点的网卡信息
        current_bytes = []
        current_iterations = []
        current_bw_average = []
        in_performance_section = False

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue
            # 添加测试时间识别逻辑（支持多种测试类型）
            if any(keyword in line for keyword in ["test_write_bandwidth", "test_one_node_all_reduce_perf", "test_all_reduce_perf", "稳定性检查"]):
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)

                    # 检查结尾状态
                    if 'start' in line:
                        if not step_start_time:  # 只记录第一个开始时间
                            step_start_time = timestamp
                            print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line or 'succeed' in line:
                        step_end_time = timestamp  # 记录最后一个结束时间
                        print(f"发现测试结束时间: {step_end_time}")
                        
            # 识别节点IP（格式：172.16.100.71:）
            # 当识别到节点IP格式时，进入性能数据解析模式
            node_ip_match = re.match(r'^(\d+\.\d+\.\d+\.\d+):', line)
            if node_ip_match:
                # 保存之前节点的数据
                if current_node_ip and current_bytes and current_nic:
                    performance_data.append({
                        'node': current_node_ip,
                        'nic': current_nic,
                        'bytes': current_bytes.copy(),
                        'iterations': current_iterations.copy(),
                        'bw_average': current_bw_average.copy()
                    })
                    print(f"保存节点 {current_node_ip} 的性能数据: {len(current_bytes)} 条")
                
                # 开始新节点的数据收集
                current_node_ip = node_ip_match.group(1)
                current_node_ips.add(current_node_ip)
                current_nic = ""
                current_bytes = []
                current_iterations = []
                current_bw_average = []
                in_performance_section = False  # 重置，等待进入性能数据区域
                print(f"发现节点: {current_node_ip}")

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "ib_pod"  # 默认为端口异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]格式）
                if "P[" in line:
                    scopeType = "ib_pod"
                    # 解析端口号（pod）
                    # 例如：SwRawBerError, check2 sw raw_ber, P[7] raw_ber: 期望->小于1e-06，实际->6.22E-06, failed

                    # 查找 P[数字] 模式
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)

                # 判断是否为网卡性能异常（包含MaxBandwidthError等）
                elif "MaxBandwidthError" in line or "shca_" in line:
                    # 根据具体错误类型确定scopeType
                    if "MaxBandwidthError" in line:
                        scopeType = "ib_test"  # 带宽测试异常
                    elif "CaPerfqueryError" in line:
                        scopeType = "ib_nic"  # 网卡查询异常
                    else:
                        scopeType = "ib_nic"  # 默认为网卡异常

                    # 解析节点IP和网卡信息
                    # 例如：MaxBandwidthError, 172.16.100.77: shca_1->shca_2 点对点测试网卡性能不符合要求

                    # 查找IP地址
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)

                    # 查找网卡信息 - 支持两种格式
                    # 格式1: shca_1->shca_2 (点对点测试) - 解析两个网卡
                    nic_match = re.search(r'(shca_\d+)->(shca_\d+)', line)
                    if nic_match:
                        # 两个网卡都解析出来，用逗号分隔
                        nic_no = f"{nic_match.group(1)},{nic_match.group(2)}"  # shca_1,shca_2
                    else:
                        # 格式2: 172.16.100.75 shca_1: (单网卡测试) - 只解析一个网卡
                        nic_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+(shca_\d+):', line)
                        if nic_match:
                            nic_no = nic_match.group(2)  # shca_1

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "ib_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_nic":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 检查是否包含节点IP和网卡信息（用于收集所有涉及的节点）
            elif "shca_" in line and "->" in line:
                # 解析格式: 172.16.100.77_shca_2_LinkDownedCounter -> 0
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)', line)
                if ip_match:
                    current_node_ips.add(ip_match.group(1))

            # 检查是否进入性能数据部分（支持两种格式：Bidirectional 和 非 Bidirectional）
            elif "RDMA_Write" in line and "BW Test" in line:
                in_performance_section = True
                print(f"✅ 进入性能测试区域: {line.strip()}")

            # 从性能测试配置中获取网卡信息
            elif in_performance_section and "Device" in line and "shca_" in line:
                # 解析格式: Device         : shca_1
                nic_match = re.search(r'shca_\d+', line)
                if nic_match:
                    current_nic = nic_match.group(0)
                    print(f"解析到设备信息: {current_nic}")

            # 检查性能数据表头，确保后续数据能被正确解析
            elif in_performance_section and "#bytes" in line and "#iterations" in line and "BW average" in line:
                print(f"发现性能数据表头: {line}")

            # 解析性能数据表格中的行（RDMA_Write格式）
            # 注意：即使遇到错误，只要在性能区域内，仍然要解析性能数据
            if in_performance_section and re.match(r'^\d+\s+\d+', line) and not line.startswith('#'):
                # RDMA_Write格式: #bytes #iterations BW peak[Gb/sec] BW average[Gb/sec] MsgRate[Mpps]
                parts = line.split()
                if len(parts) >= 5:
                    # 格式：bytes iterations BW_peak BW_average MsgRate
                    try:
                        bytes_val = int(parts[0])
                        iterations = int(parts[1])
                        bw_val = float(parts[3])  # BW average在第4列（索引3）
                        # 只添加有效的性能数据（iterations > 0 且 bw_val > 0）
                        if iterations > 0 and bw_val > 0:
                            current_bytes.append(bytes_val)
                            current_iterations.append(iterations)
                            current_bw_average.append(bw_val)
                            print(f"解析性能数据: bytes={bytes_val}, iterations={iterations}, bw={bw_val} Gb/s")
                    except (ValueError, IndexError) as e:
                        print(f"解析性能数据失败: {line}, 错误: {e}")
                elif len(parts) >= 4:
                    # 兼容旧格式：只有4列时，第4列可能是BW average
                    try:
                        bytes_val = int(parts[0])
                        iterations = int(parts[1])
                        bw_val = float(parts[3])
                        current_bytes.append(bytes_val)
                        current_iterations.append(iterations)
                        current_bw_average.append(bw_val)
                        print(f"解析性能数据(兼容格式): bytes={bytes_val}, iterations={iterations}, bw={bw_val} Gb/s")
                    except (ValueError, IndexError):
                        pass

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }
                stream_key = ""
                # 根据scopeType添加不同的字段
                if error_info['scope_type'] == "ib_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_test_error"
                elif error_info['scope_type'] == "ib_nic":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_nic_error"
                elif error_info['scope_type'] == "ib_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "ib_pod_error"

                if self.push_to_redis(log_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_name} 未发现异常信息")

        # 保存最后一个节点的性能数据
        if current_node_ip and current_bytes and current_nic:
            performance_data.append({
                'node': current_node_ip,
                'nic': current_nic,
                'bytes': current_bytes.copy(),
                'iterations': current_iterations.copy(),
                'bw_average': current_bw_average.copy()
            })
            print(f"保存最后一个节点 {current_node_ip} 的性能数据: {len(current_bytes)} 条")

        # 推送性能数据到Redis（包含温度信息）
        print(f"调试：准备推送性能数据，performance_data长度={len(performance_data)}")
        if performance_data:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(performance_data)} 组性能数据")
            print("\n=== 推送带宽测试数据到管理节点Redis ===")

            result_data = {
                "bw_unit": "Gb/sec",
                "performance_data": [],
                "LogFile": log_file_path,
                "ScopeType": "ib_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2"
            }

            # 将每个节点的性能数据添加到performance_data数组中
            for perf_data in performance_data:
                performance_item = {
                    "node": perf_data['node'],
                    "nic": perf_data['nic'],
                    "bytes": [],  # 按照要求传空列表
                    "iterations": [],  # 按照要求传空列表
                    "bw_average": perf_data['bw_average']
                }
                result_data["performance_data"].append(performance_item)

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_name, 0, "稳定性测试数据获取成功", "", result_data, "ib_nic_performance",
                                  unified_task_id, step=number):
                print("✅ 成功推送带宽测试数据到管理节点Redis")
            else:
                print("❌ 推送带宽测试数据失败")
        else:
            # 即使没有性能数据，也推送一个空数据模板
            print(f"\n[第{number}步] 日志文件 {log_name} 未发现性能数据，准备推送空数据模板")
            print(f"[第{number}步] 调试：performance_data为空，准备推送空模板")
            print("\n=== 推送空性能数据模板到管理节点Redis ===")
            
            try:
                result_data = {
                    "bw_unit": "Gb/sec",
                    "performance_data": [],
                    "LogFile": log_file_path,
                    "ScopeType": "ib_test",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4()),
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }
                
                # 使用公用方法添加温度信息
                self.add_temperature_to_result(result_data, temperature_data)
                
                if self.push_to_redis(log_name, 0, "稳定性测试数据获取成功（无数据）", "", result_data, "ib_nic_performance",
                                      unified_task_id, step=number):
                    print(f"[第{number}步] ✅ 成功推送空性能数据模板到管理节点Redis")
                else:
                    print(f"[第{number}步] ❌ 推送空性能数据模板失败")
            except Exception as e:
                print(f"[第{number}步] ❌ 推送空性能数据模板时发生异常: {e}")
                import traceback
                traceback.print_exc()

        self.push_link_quality_metrics(log_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_ib_log_by_number_10(self, log_file_path: str, number: int = 10, log_name: str = None):
        """解析10.out文件 - 综合测试（蛇形打流为一组节点聚合的性能数据）"""
        if log_name is None:
            log_name = os.path.basename(log_file_path)
        print(f"解析{log_name}文件 - 综合测试（蛇形打流聚合）")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")

        # 链路质量数据将在后面分别解析射手和天龙的数据
        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)

        # 遍历每一行，查找错误信息和聚合性能
        current_node_ips = set()  # 使用set去重
        # 修改：为每个网卡分别保存性能数据
        performance_data_by_nic = {}  # {nic: {'bytes': [], 'iterations': [], 'bw_average': []}}
        current_nic = ""
        in_performance_section = False

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑（识别蛇形打流段）
            if any(keyword in line for keyword in ["test_write_bandwidth", "stress_set", "close_stress"]):
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)
                    # 检查结尾状态
                    if 'start' in line and "test_write_bandwidth" in line:
                        if not step_start_time:
                            step_start_time = timestamp
                            print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line or 'succeed' in line:
                        step_end_time = timestamp
                        print(f"发现测试结束时间: {step_end_time}")

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "ib_pod"  # 默认为端口异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]格式）
                if "P[" in line:
                    scopeType = "ib_pod"
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)

                # 判断是否为网卡性能异常（包含MaxBandwidthError等）
                elif "MaxBandwidthError" in line or "shca_" in line:
                    if "MaxBandwidthError" in line:
                        scopeType = "ib_test"  # 带宽测试异常
                    elif "CaPerfqueryError" in line:
                        scopeType = "ib_nic"  # 网卡查询异常
                    else:
                        scopeType = "ib_nic"  # 默认为网卡异常

                    # 解析节点IP和网卡信息
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)
                        current_node_ips.add(node_ip)

                    # 查找网卡信息
                    nic_match = re.search(r'(shca_\d+)->(shca_\d+)', line)
                    if nic_match:
                        nic_no = f"{nic_match.group(1)},{nic_match.group(2)}"
                    else:
                        nic_match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+(shca_\d+):', line)
                        if nic_match:
                            nic_no = nic_match.group(2)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "ib_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_nic":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "ib_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 收集节点IP（来自计数器段落的带有IP_前缀的行）
            elif "shca_" in line and "_" in line:
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)', line)
                if ip_match:
                    current_node_ips.add(ip_match.group(1))

            # 进入蛇形打流性能段（支持两种格式：Bidirectional 和 非 Bidirectional）
            elif "RDMA_Write" in line and "BW Test" in line:
                in_performance_section = True
                print(f"✅ 进入性能测试区域: {line.strip()}")

            # 网卡信息 - 修改：当检测到新的Device时，保存之前的数据并开始新的数据收集
            elif in_performance_section and "Device" in line and "shca_" in line:
                # 解析新的网卡信息
                nic_match = re.search(r'shca_\d+', line)
                if nic_match:
                    new_nic = nic_match.group(0)
                    # 如果是新的网卡，初始化数据结构
                    if new_nic != current_nic:
                        if current_nic:  # 如果之前有网卡，说明切换了
                            print(f"切换网卡: {current_nic} -> {new_nic}")
                        current_nic = new_nic
                        # 为新网卡初始化数据结构
                        if current_nic not in performance_data_by_nic:
                            performance_data_by_nic[current_nic] = {
                                'bytes': [],
                                'iterations': [],
                                'bw_average': []
                            }
                        print(f"解析到设备信息: {current_nic}")

            # 表头
            elif in_performance_section and "#bytes" in line and "#iterations" in line and "BW average" in line:
                print(f"发现性能数据表头: {line}")

            # 解析行（跳过表头行和空行）
            if in_performance_section and current_nic and re.match(r'^\d+\s+\d+', line) and not line.startswith('#'):
                parts = line.split()
                if len(parts) >= 5:
                    try:
                        bytes_val = int(parts[0])
                        iterations = int(parts[1])
                        bw_val = float(parts[3])  # BW average在第4列（索引3）
                        # 只添加有效的性能数据（iterations > 0 且 bw_val > 0）
                        if iterations > 0 and bw_val > 0:
                            # 确保当前网卡的数据结构存在
                            if current_nic not in performance_data_by_nic:
                                performance_data_by_nic[current_nic] = {
                                    'bytes': [],
                                    'iterations': [],
                                    'bw_average': []
                                }
                            performance_data_by_nic[current_nic]['bytes'].append(bytes_val)
                            performance_data_by_nic[current_nic]['iterations'].append(iterations)
                            performance_data_by_nic[current_nic]['bw_average'].append(bw_val)
                            print(f"解析聚合性能 [{current_nic}]: bytes={bytes_val}, iter={iterations}, bw={bw_val}")
                    except (ValueError, IndexError) as e:
                        print(f"解析性能数据失败: {line}, 错误: {e}")

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }
                stream_key = ""
                # 根据scopeType添加不同的字段
                if error_info['scope_type'] == "ib_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_test_error"
                elif error_info['scope_type'] == "ib_nic":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "ib_nic_error"
                elif error_info['scope_type'] == "ib_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "ib_pod_error"

                if self.push_to_redis(log_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_name} 未发现异常信息")

        # 推送性能数据到Redis（包含温度信息）
        # 修改：为每个网卡分别推送数据
        print(f"调试：准备推送性能数据，网卡数量={len(performance_data_by_nic)}")
        if performance_data_by_nic:
            # 为每个网卡分别推送数据
            for nic, perf_data in performance_data_by_nic.items():
                if perf_data['bw_average']:  # 如果有性能数据
                    print(f"\n推送网卡 {nic} 的性能数据: {len(perf_data['bw_average'])} 条")
                    result_data = {
                        "node_ip": list(current_node_ips),
                        "bytes": perf_data['bytes'],
                        "nic": nic,
                        "bw_average": perf_data['bw_average'],
                        "bw_unit": "Gb/sec",
                        "iterations": perf_data['iterations'],
                        "LogFile": log_file_path,
                        "ScopeType": "ib_test",
                        "CreateTime": datetime.now().isoformat(),
                        "UUID": str(uuid.uuid4()),
                        "stepStart": step_start_time if step_start_time else "1",
                        "stepEnd": step_end_time if step_end_time else "2"
                    }

                    self.add_temperature_to_result(result_data, temperature_data)

                    if self.push_to_redis(log_name, 0, f"蛇形打流测试数据获取成功({nic})", "", result_data, "ib_nic_performance",
                                          unified_task_id, step=number):
                        print(f"[第{number}步] ✅ 成功推送网卡 {nic} 的蛇形打流性能数据到管理节点Redis")
                    else:
                        print(f"[第{number}步] ❌ 推送网卡 {nic} 的蛇形打流性能数据失败")
        else:
            try:
                result_data = {
                    "node_ip": list(current_node_ips),
                    "bytes": [],
                    "nic": "",
                    "bw_average": [],
                    "bw_unit": "Gb/sec",
                    "iterations": [],
                    "LogFile": log_file_path,
                    "ScopeType": "ib_test",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4()),
                    "stepStart": step_start_time if step_start_time else "1",
                    "stepEnd": step_end_time if step_end_time else "2"
                }

                self.add_temperature_to_result(result_data, temperature_data)

                if self.push_to_redis(log_name, 0, "蛇形打流测试数据获取成功（无数据）", "", result_data, "ib_nic_performance",
                                      unified_task_id, step=number):
                    print(f"[第{number}步] ✅ 成功推送空蛇形打流性能模板")
            except Exception as e:
                print(f"[第{number}步] ❌ 推送蛇形打流性能数据模板时发生异常: {e}")
                import traceback
                traceback.print_exc()

        # 分别推送射手和天龙的链路质量数据
        # 射手（交换机）链路质量数据 - 使用现有方法
        sw_link_quality_metrics = self.parse_sw_link_quality_metrics(lines)
        if sw_link_quality_metrics:
            self.push_link_quality_metrics(log_name, log_file_path, sw_link_quality_metrics, unified_task_id, number, "sw")
        
        # 天龙（网卡）链路质量数据 - 使用新方法
        ca_link_quality_metrics = self.parse_ca_link_quality_metrics(lines)
        if ca_link_quality_metrics:
            self.push_ca_link_quality_metrics(log_name, log_file_path, ca_link_quality_metrics, unified_task_id, number)


    """
    标准交换机解析
    """

    def process_std_log_by_number_1(self, log_file_path: str, number: int = 1):
        """解析标准交换机1.out文件 - 基础检查"""
        print("解析标准交换机1.out文件 - 基础检查")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            link_quality_metrics = self.parse_link_quality_metrics(content.splitlines())

            # 解析标准交换机基础信息
            switch_info = self.parse_std_switch_info(content)
            if switch_info:
                # 组装交换机信息结果
                result_data = {
                    "MACAddress": switch_info.get('MACAddress', ''),
                    "PN": switch_info.get('PN', ''),
                    "fwVersion": switch_info.get('fwVersion', ''),
                    "guid": switch_info.get('guid', ''),
                    "chip_id": switch_info.get('chip_id', ''),
                    "SN": switch_info.get('SN', ''),
                    "cpld1": switch_info.get('cpld1', ''),
                    "cpld2": switch_info.get('cpld2', ''),
                    "LogFile": log_file_path,  # 使用完整文件路径
                    "ScopeType": "std_switch",
                    "CreateTime": datetime.now().isoformat(),
                    "UUID": str(uuid.uuid4())
                }

                # 推送到Redis
                self.push_to_redis(log_file_name, 0, "标准交换机基础信息获取成功", "", result_data, "std_switch_info",
                                   unified_task_id, step=number)

        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_std_log_by_number_2(self, log_file_path: str, number: int = 2):
        """解析标准交换机2.out文件 - 信息收集"""
        print("解析标准交换机2.out文件 - 信息收集")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        scopeType = "std_sol"
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找错误信息
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 添加节点IP和网卡信息
                    errors.append(error_info)
                    self.print_error_info(error_info)

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "std_nic_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_std_log_by_number_3(self, log_file_path: str, number: int = 2):
        """解析标准交换机2.out文件 - 信息收集"""
        print("解析标准交换机3.out文件 - 信息收集")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        scopeType = "std_opensm"
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找错误信息
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 添加节点IP和网卡信息
                    errors.append(error_info)
                    self.print_error_info(error_info)

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "std_nic_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_std_log_by_number_4(self, log_file_path: str, number: int = 4):
        """解析标准交换机4.out文件 - 错误检查"""
        print("解析标准交换机4.out文件 - 错误检查")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []
        scopeType = "std_pod"
        link_quality_metrics: Dict[int, Dict[str, Any]] = {}

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 遍历每一行，查找错误信息
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 检查是否包含错误信息（以Error结尾或包含failed）
            if line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 解析端口号（pod）
                pod = ""
                # 从错误信息中提取端口号，例如：
                # "SwRawBerError, check sw raw_ber, P[65] raw_ber: 期望->小于1e-06，实际->1.12E-05, failed"
                # "SwCableTempError, check sw cable_temp, P[41] cable_temp: 期望->小于60，实际->N/A, failed"

                # 查找 P[数字] 模式
                pod_match = re.search(r'P\[(\d+)\]', line)
                if pod_match:
                    pod = pod_match.group(1)
                else:
                    # 如果没有找到 P[数字] 模式，尝试查找其他模式
                    pod_match = re.search(r'sw P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 添加端口号信息
                    error_info['pod'] = pod
                    errors.append(error_info)
                    self.print_error_info(error_info)

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "pod": error_info.get('pod', '')
                }

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      "std_pod_error", unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_std_log_by_number_5(self, log_file_path: str, number: int = 5):
        """解析标准交换机5.out文件 - 性能测试"""
        print("解析标准交换机5.out文件 - 性能测试")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)
        # 遍历每一行，查找错误信息和性能数据
        current_node_ip = ""
        current_nic = ""
        current_bytes = []
        current_iterations = []
        current_bw_average = []
        in_performance_section = False
        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑
            if "test_write_bandwidth" in line:
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)
                    # 检查结尾状态 - 使用更宽松的匹配
                    line_clean = line.strip()
                    if 'start' in line_clean:
                        step_start_time = timestamp
                        print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line_clean or 'succeed' in line_clean:
                        step_end_time = timestamp
                        print(f"发现测试结束时间: {step_end_time}")
                    print(f"原始行内容: '{line}'")  # 添加调试信息

            # 检查是否包含错误信息（以Error结尾）
            elif 'Error' in line and ',' in line and not line.startswith('  - sw P['):
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "std_test"  # 默认为测试异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]）
                if "P[" in line:
                    scopeType = "std_pod"  # 端口异常
                    # 解析端口号
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)
                else:
                    scopeType = "std_test"  # 测试异常

                # 查找IP地址
                ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                if ip_match:
                    node_ip = ip_match.group(1)

                # 查找网卡信息
                nic_match = re.search(r'(shca_\d+)', line)
                if nic_match:
                    nic_no = nic_match.group(1)

                # 构建错误信息 - 根据scopeType调整字段
                error_info = {
                    'uuid': str(uuid.uuid4()),
                    'error_type': line.split(',')[0] if ',' in line else line,
                    'error_desc': line,
                    'log_name': log_file_name,
                    'create_time': datetime.now().isoformat(),
                    'scope_type': scopeType
                }

                # 根据scopeType添加相应字段
                if scopeType == "std_pod":
                    error_info['pod'] = pod
                    # std_pod 不包含 node_ip 和 nic_no
                elif scopeType == "std_test":
                    error_info['node_ip'] = node_ip
                    error_info['nic_no'] = nic_no
                    # std_test 不包含 pod

                errors.append(error_info)
                self.print_error_info(error_info)

            # 性能数据解析
            elif "RDMA_Write Bidirectional BW Test" in line:
                in_performance_section = True
                current_bytes = []
                current_iterations = []
                current_bw_average = []
                print("✅ 进入性能测试区域")

            elif in_performance_section and "Device" in line:
                # 解析设备信息
                device_match = re.search(r'Device\s+:\s+(shca_\d+)', line)
                if device_match:
                    current_nic = device_match.group(1)
                    print(f"解析到设备信息: {current_nic}")

            elif in_performance_section and re.match(r'^\s*\d+\s+\d+\s+\d+\.\d+\s+\d+\.\d+\s+\d+\.\d+', line):
                # 解析性能数据行
                parts = line.strip().split()
                if len(parts) >= 5:
                    try:
                        bytes_val = int(parts[0])
                        iterations = int(parts[1])
                        bw_average = float(parts[3])

                        current_bytes.append(bytes_val)
                        current_iterations.append(iterations)
                        current_bw_average.append(bw_average)
                        print(f"解析到性能数据: bytes={bytes_val}, iterations={iterations}, bw={bw_average}")
                    except ValueError:
                        print(f"解析性能数据失败: {line}")

        # 推送异常信息到Redis（采用与process_std_log_by_number_4相同的模式）
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid']
                }

                # 根据scopeType添加不同的字段和stream_key
                if error_info['scope_type'] == "std_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "std_pod_error"
                elif error_info['scope_type'] == "std_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "std_test_error"
                else:
                    stream_key = "std_switch_error"

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")
        else:
            print(f"日志文件 {log_file_name} 中未发现异常信息")

        # 如果有性能数据，推送到Redis
        if current_bytes and current_iterations and current_bw_average:
            result_data = {
                "benchmark": "std_test",
                "stepStart": step_start_time,
                "stepEnd": step_end_time,
                "node_ip": current_node_ip,
                "nic": current_nic,
                "bytes": current_bytes,
                "iterations": current_iterations,
                "bw_average": current_bw_average,
                "bw_unit": "Gb/sec",
                "LogFile": log_file_path,
                "ScopeType": "std_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4())
            }

            # 推送到Redis
            self.push_to_redis(log_file_name, 0, "标准交换机性能测试数据获取成功", "", result_data, "std_test",
                               unified_task_id, step=number)
        else:
            # 即使没有性能数据，也推送一个空数据模板
            print(f"\n日志文件 {log_file_name} 未发现性能数据，推送空数据模板")
            print("\n=== 推送空性能数据模板到管理节点Redis ===")
            
            result_data = {
                "benchmark": "std_test",
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2",
                "node_ip": current_node_ip if current_node_ip else "",
                "nic": current_nic if current_nic else "",
                "bytes": [],  # 空数组
                "iterations": [],  # 空数组
                "bw_average": [],  # 空数组
                "bw_unit": "Gb/sec",
                "LogFile": log_file_path,
                "ScopeType": "std_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4())
            }

            # 推送到Redis
            if self.push_to_redis(log_file_name, 0, "标准交换机性能测试数据获取成功（无数据）", "", result_data, "std_test",
                                  unified_task_id, step=number):
                print("✅ 成功推送空性能数据模板到管理节点Redis")
            else:
                print("❌ 推送空性能数据模板失败")

        # 正确统计性能数据组数 - 如果有性能数据就算1组
        performance_count = 1 if (current_bytes and current_iterations and current_bw_average) else 0
        print(f"解析完成，发现 {len(errors)} 个错误，{performance_count} 组性能数据")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)

    def process_std_log_by_number_6(self, log_file_path: str, number: int = 6):
        """解析标准交换机6.out文件 - 稳定性测试"""
        print("解析标准交换机6.out文件 - 稳定性测试")

        # 为整个日志文件生成统一的task ID
        unified_task_id = f"SUGON-{str(uuid.uuid4())}"

        # 从文件路径中提取日志文件名
        log_file_name = os.path.basename(log_file_path)

        if not os.path.exists(log_file_path):
            print(f"日志文件不存在: {log_file_path}")
            return

        errors = []
        performance_data = []
        lines = []

        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"读取日志文件失败: {e}")
            return

        print(f"读取到 {len(lines)} 行日志")
        link_quality_metrics = self.parse_link_quality_metrics(lines)

        # 使用公用方法解析温度数据
        temperature_data = self.parse_temperature_data(lines)
        print(f"解析到温度数据: {len(temperature_data)} 条")

        # 遍历每一行，查找错误信息、性能数据和时间信息
        current_node_ip = ""
        current_nic = ""
        current_bytes = []
        current_iterations = []
        current_bw_average = []
        in_performance_section = False

        # 添加测试时间识别变量
        step_start_time = ""
        step_end_time = ""

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 添加测试时间识别逻辑 - 根据实际的6.out日志格式调整
            if "check_sw_perfquery" in line or "check_sw_raw_ber" in line or "check_sw_cable_temp" in line or "check_sw_port_temp" in line:
                # 解析时间戳
                time_match = re.match(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                if time_match:
                    timestamp = time_match.group(1)
                    # 检查结尾状态 - 使用更宽松的匹配
                    line_clean = line.strip()
                    if 'start' in line_clean:
                        if not step_start_time:  # 只记录第一个开始时间
                            step_start_time = timestamp
                            print(f"发现测试开始时间: {step_start_time}")
                    elif 'failed' in line_clean or 'succeed' in line_clean:
                        step_end_time = timestamp
                        print(f"发现测试结束时间: {step_end_time}")

            # 检查是否包含错误信息（以Error结尾或包含failed）
            elif line.endswith('Error') or line.endswith('failed') or 'Error' in line:
                print(f"发现异常行: '{line}'")

                # 根据错误类型确定scopeType
                scopeType = "std_test"  # 默认为测试异常
                node_ip = ""
                nic_no = ""
                pod = ""

                # 判断是否为端口异常（包含P[数字]格式）
                if "P[" in line:
                    scopeType = "std_pod"
                    # 解析端口号（pod）
                    pod_match = re.search(r'P\[(\d+)\]', line)
                    if pod_match:
                        pod = pod_match.group(1)
                else:
                    scopeType = "std_test"  # 测试异常
                    # 查找IP地址
                    ip_match = re.search(r'(\d+\.\d+\.\d+\.\d+)', line)
                    if ip_match:
                        node_ip = ip_match.group(1)

                    # 查找网卡信息
                    nic_match = re.search(r'(shca_\d+)', line)
                    if nic_match:
                        nic_no = nic_match.group(1)

                # 解析异常信息，复用parse_error_line方法
                error_info = self.parse_error_line(line, log_file_path, scopeType)
                if error_info:
                    # 根据scopeType添加不同的字段
                    if scopeType == "std_test":
                        error_info['node_ip'] = node_ip
                        error_info['nic_no'] = nic_no
                    elif scopeType == "std_pod":
                        error_info['pod'] = pod

                    errors.append(error_info)
                    self.print_error_info(error_info)

            # 检查是否是新节点的开始（IP地址行）
            elif re.match(r'^\d+\.\d+\.\d+\.\d+:', line):
                # 保存之前的性能数据
                if current_node_ip and current_nic and current_bytes:
                    performance_data.append({
                        'node_ip': current_node_ip,
                        'nic': current_nic,
                        'bytes': current_bytes.copy(),
                        'iterations': current_iterations.copy(),
                        'bw_average': current_bw_average.copy()
                    })

                # 开始新的节点数据
                current_node_ip = line.split(':')[0]
                current_nic = ""
                current_bytes = []
                current_iterations = []
                current_bw_average = []
                in_performance_section = False

            # 检查是否找到网卡信息
            elif "Device" in line and "shca_" in line:
                nic_match = re.search(r'shca_\d+', line)
                if nic_match:
                    current_nic = nic_match.group(0)

            # 检查是否进入性能数据部分
            elif "#bytes" in line and "#iterations" in line and "BW average" in line:
                in_performance_section = True

            # 解析性能数据行
            elif in_performance_section and re.match(r'^\d+\s+\d+\s+', line):
                parts = line.split()
                if len(parts) >= 4:
                    current_bytes.append(int(parts[0]))
                    current_iterations.append(int(parts[1]))
                    current_bw_average.append(float(parts[3]))

        # 保存最后一个节点的性能数据
        if current_node_ip and current_nic and current_bytes:
            performance_data.append({
                'node_ip': current_node_ip,
                'nic': current_nic,
                'bytes': current_bytes.copy(),
                'iterations': current_iterations.copy(),
                'bw_average': current_bw_average.copy()
            })

        # 推送异常信息到Redis
        if errors:
            print(f"\n日志文件 {log_file_name} 处理完成，共发现 {len(errors)} 条异常")
            print("\n所有异常信息汇总:")
            for i, error in enumerate(errors, 1):
                print(f"{i}. {error['error_type']}: {error['error_desc']}")

            print("\n=== 推送到管理节点Redis ===")
            success_count = 0

            for error_info in errors:
                result_data = {
                    "ErrorType": error_info['error_type'],
                    "ErrorDesc": error_info['error_type'] + "," + error_info['error_desc'],
                    "LogFile": error_info['log_name'],
                    "ScopeType": error_info['scope_type'],
                    "CreateTime": error_info['create_time'],
                    "UUID": error_info['uuid'],
                    "stepStart": step_start_time if step_start_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "stepEnd": step_end_time if step_end_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

                # 根据scopeType添加不同的字段和stream_key
                if error_info['scope_type'] == "std_test":
                    result_data["node_ip"] = error_info.get('node_ip', '')
                    result_data["nic_no"] = error_info.get('nic_no', '')
                    stream_key = "std_test_error"
                elif error_info['scope_type'] == "std_pod":
                    result_data["pod"] = error_info.get('pod', '')
                    stream_key = "std_pod_error"
                else:
                    stream_key = "std_switch_error"

                if self.push_to_redis(log_file_name, 1, error_info['error_type'], error_info['error_desc'], result_data,
                                      stream_key, unified_task_id, step=number):
                    success_count += 1

            print(f"✅ 成功推送 {success_count}/{len(errors)} 条异常信息到管理节点Redis")

        # 推送温度数据到Redis（即使没有性能数据也要推送温度数据）
        if temperature_data:
            print(f"\n=== 推送温度数据到管理节点Redis ===")

            result_data = {
                "benchmark": "std_test",
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2",
                "LogFile": log_file_path,
                "ScopeType": "std_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4())
            }

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_file_name, 0, "标准交换机温度数据获取成功", "", result_data,
                                  "std_nic_performance", unified_task_id, step=number):
                print("✅ 成功推送温度数据到管理节点Redis")
            else:
                print("❌ 推送温度数据失败")
        else:
            print("❌ 未发现温度数据")

        # 推送性能数据到Redis（如果有的话）
        if performance_data:
            print(f"\n=== 推送性能数据到管理节点Redis ===")

            result_data = {
                "benchmark": "std_test",
                "stepStart": step_start_time if step_start_time else "1",
                "stepEnd": step_end_time if step_end_time else "2",
                "bw_unit": "Gb/sec",
                "LogFile": log_file_path,
                "ScopeType": "std_test",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "performance_data": []
            }

            # 将每个性能数据添加到performance_data数组中
            for perf_data in performance_data:
                performance_item = {
                    "node": perf_data['node_ip'],
                    "nic": perf_data['nic'],
                    "bytes": perf_data['bytes'],
                    "iterations": perf_data['iterations'],
                    "bw_average": perf_data['bw_average']
                }
                result_data["performance_data"].append(performance_item)

            # 使用公用方法添加温度信息
            self.add_temperature_to_result(result_data, temperature_data)

            if self.push_to_redis(log_file_name, 0, "标准交换机稳定性测试数据获取成功", "", result_data,
                                  "std_nic_performance", unified_task_id, step=number):
                print("✅ 成功推送性能数据到管理节点Redis")
            else:
                print("❌ 推送性能数据失败")

        # 总结输出
        total_items = len(errors) + (1 if temperature_data else 0) + (1 if performance_data else 0)
        print(
            f"\n解析完成，发现 {len(errors)} 个错误，{len(temperature_data)} 条温度数据，{len(performance_data)} 组性能数据")

        self.push_link_quality_metrics(log_file_name, log_file_path, link_quality_metrics, unified_task_id, number)


    def parse_link_quality_metrics(self, lines: Iterable[str]) -> Dict[int, Dict[str, Any]]:
        """解析链路质量相关数据（兼容旧方法，调用parse_sw_link_quality_metrics）。"""
        return self.parse_sw_link_quality_metrics(lines)

    def parse_sw_link_quality_metrics(self, lines: Iterable[str]) -> Dict[int, Dict[str, Any]]:
        """解析射手（交换机）链路质量相关数据。"""
        metrics: Dict[int, Dict[str, Any]] = {}
        in_sw_section = False  # 标记是否在射手数据段

        for raw_line in lines:
            line = raw_line.strip()
            
            # 检查是否进入射手数据段
            if "射手端口每条lan的ce_max:" in line or "射手端口每条lan的symbol_ber:" in line or "射手端口uce:" in line:
                in_sw_section = True
                print(f"✅ 进入射手链路质量数据段: {line}")
                continue
            elif line.startswith("天龙") or line.startswith("2025-") or (line.startswith("check_") and "天龙" in line):
                # 遇到天龙数据段或其他非射手数据段，退出射手数据段
                in_sw_section = False
                continue
            
            # 只解析射手数据段中的数据
            if not in_sw_section or not line.startswith('- '):
                continue

            entry = line[2:].strip()

            ce_match = re.match(r'sw P\[(\d+)\]\s+ce_max_lane(\d+)\s+(\S+)', entry)
            symbol_match = re.match(r'sw P\[(\d+)\]\s+symbol_ber_lane(\d+)\s+(\S+)', entry)
            uce_match = re.match(r'sw P\[(\d+)\]\s+uce\s+(\S+)', entry)

            if ce_match:
                port = int(ce_match.group(1))
                lane = int(ce_match.group(2))
                value = ce_match.group(3)
                port_metrics = metrics.setdefault(port, {"ce_max": {}, "symbol_ber": {}, "uce": None})
                port_metrics["ce_max"][lane] = value
            elif symbol_match:
                port = int(symbol_match.group(1))
                lane = int(symbol_match.group(2))
                value = symbol_match.group(3)
                port_metrics = metrics.setdefault(port, {"ce_max": {}, "symbol_ber": {}, "uce": None})
                port_metrics["symbol_ber"][lane] = value
            elif uce_match:
                port = int(uce_match.group(1))
                value = uce_match.group(2)
                port_metrics = metrics.setdefault(port, {"ce_max": {}, "symbol_ber": {}, "uce": None})
                port_metrics["uce"] = value

        if metrics:
            total_ce = sum(len(data.get("ce_max", {})) for data in metrics.values())
            total_symbol = sum(len(data.get("symbol_ber", {})) for data in metrics.values())
            total_uce = sum(1 for data in metrics.values() if data.get("uce") is not None)
            print(
                f"解析到射手链路质量数据: 端口数={len(metrics)}, "
                f"ce_max条目={total_ce}, symbol_ber条目={total_symbol}, uce条目={total_uce}"
            )
        else:
            print("未从日志中解析到射手链路质量数据")

        return metrics

    def parse_ca_link_quality_metrics(self, lines: Iterable[str]) -> Dict[str, Dict[str, Dict[str, Any]]]:
        """
        解析天龙（网卡）链路质量相关数据
        返回格式: {nic: {node_ip: {'ce_max': {lane: value}, 'symbol_ber': {lane: value}, 'uce': value}}}
        例如: {'shca_0': {'172.16.119.57': {'ce_max': {0: '2', 1: '2', ...}, 'symbol_ber': {...}, 'uce': '0'}}}
        """
        metrics: Dict[str, Dict[str, Dict[str, Any]]] = {}  # {nic: {node_ip: {ce_max: {}, symbol_ber: {}, uce: value}}}
        current_section = ""  # 当前解析的数据段类型
        current_nic = ""  # 当前解析的网卡

        for raw_line in lines:
            line = raw_line.strip()
            if not line:
                continue

            # 识别天龙数据段的开始
            if "天龙shca_0每条lan的ce_max:" in line:
                current_section = "ce_max"
                current_nic = "shca_0"
                print(f"✅ 进入天龙 {current_nic} ce_max 数据段")
                continue
            elif "天龙shca_1每条lan的ce_max:" in line:
                current_section = "ce_max"
                current_nic = "shca_1"
                print(f"✅ 进入天龙 {current_nic} ce_max 数据段")
                continue
            elif "天龙shca_0原始误码率:" in line:
                current_section = "uce"
                current_nic = "shca_0"
                print(f"✅ 进入天龙 {current_nic} uce 数据段")
                continue
            elif "天龙shca_1原始误码率:" in line:
                current_section = "uce"
                current_nic = "shca_1"
                print(f"✅ 进入天龙 {current_nic} uce 数据段")
                continue
            elif "天龙shca_0每条lan的symbol_ber:" in line:
                current_section = "symbol_ber"
                current_nic = "shca_0"
                print(f"✅ 进入天龙 {current_nic} symbol_ber 数据段")
                continue
            elif "天龙shca_1每条lan的symbol_ber:" in line:
                current_section = "symbol_ber"
                current_nic = "shca_1"
                print(f"✅ 进入天龙 {current_nic} symbol_ber 数据段")
                continue
            elif line.startswith("2025-") or (line.startswith("check_") and "天龙" not in line):
                # 遇到其他段，重置
                current_section = ""
                current_nic = ""
                continue

            # 解析天龙数据行
            if current_nic and current_section and line.startswith('- '):
                entry = line[2:].strip()
                
                if current_section == "ce_max":
                    # 格式: 172.16.119.57_shca_0_ce_max_lane0 2
                    ca_ce_match = re.match(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)_ce_max_lane(\d+)\s+(\S+)', entry)
                    if ca_ce_match:
                        node_ip = ca_ce_match.group(1)
                        nic = ca_ce_match.group(2)
                        lane = int(ca_ce_match.group(3))
                        value = ca_ce_match.group(4)
                        
                        if nic not in metrics:
                            metrics[nic] = {}
                        if node_ip not in metrics[nic]:
                            metrics[nic][node_ip] = {"ce_max": {}, "symbol_ber": {}, "uce": None}
                        metrics[nic][node_ip]["ce_max"][lane] = value
                
                elif current_section == "symbol_ber":
                    # 格式: 172.16.119.58_shca_0_symbol_ber_lane0 1.38E-08
                    ca_symbol_match = re.match(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)_symbol_ber_lane(\d+)\s+(\S+)', entry)
                    if ca_symbol_match:
                        node_ip = ca_symbol_match.group(1)
                        nic = ca_symbol_match.group(2)
                        lane = int(ca_symbol_match.group(3))
                        value = ca_symbol_match.group(4)
                        
                        if nic not in metrics:
                            metrics[nic] = {}
                        if node_ip not in metrics[nic]:
                            metrics[nic][node_ip] = {"ce_max": {}, "symbol_ber": {}, "uce": None}
                        metrics[nic][node_ip]["symbol_ber"][lane] = value
                
                elif current_section == "uce":
                    # 格式: 172.16.119.61_shca_0_uce 0
                    ca_uce_match = re.match(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)_uce\s+(\S+)', entry)
                    if ca_uce_match:
                        node_ip = ca_uce_match.group(1)
                        nic = ca_uce_match.group(2)
                        value = ca_uce_match.group(3)
                        
                        if nic not in metrics:
                            metrics[nic] = {}
                        if node_ip not in metrics[nic]:
                            metrics[nic][node_ip] = {"ce_max": {}, "symbol_ber": {}, "uce": None}
                        metrics[nic][node_ip]["uce"] = value

        # 统计信息
        if metrics:
            total_nics = len(metrics)
            total_nodes = sum(len(nodes) for nodes in metrics.values())
            total_ce = sum(sum(len(data.get("ce_max", {})) for data in nodes.values()) for nodes in metrics.values())
            total_symbol = sum(sum(len(data.get("symbol_ber", {})) for data in nodes.values()) for nodes in metrics.values())
            total_uce = sum(sum(1 for data in nodes.values() if data.get("uce") is not None) for nodes in metrics.values())
            print(
                f"解析到天龙链路质量数据: 网卡数={total_nics}, 节点数={total_nodes}, "
                f"ce_max条目={total_ce}, symbol_ber条目={total_symbol}, uce条目={total_uce}"
            )
        else:
            print("未从日志中解析到天龙链路质量数据")

        return metrics

    def push_link_quality_metrics(
        self,
        log_name: str,
        log_file_path: str,
        link_quality_metrics: Dict[int, Dict[str, Any]],
        unified_task_id: str,
        step: int,
        link_type: str = "sw"
    ):
        """单独推送链路质量数据（射手/交换机）。"""
        if not link_quality_metrics:
            print("未收集到链路质量数据，跳过推送")
            return

        ce_data = []
        symbol_data = []
        uce_data = []

        for port in sorted(link_quality_metrics):
            data = link_quality_metrics[port]
            ce_map = data.get("ce_max", {})
            symbol_map = data.get("symbol_ber", {})
            uce_value = data.get("uce")

            if ce_map:
                ce_item: Dict[str, Any] = {"pod": port}
                for lane in sorted(ce_map):
                    ce_item[f"ce_max_lane{lane}"] = ce_map[lane]
                ce_data.append(ce_item)

            if symbol_map:
                symbol_item: Dict[str, Any] = {"pod": port}
                for lane in sorted(symbol_map):
                    symbol_item[f"symbol_ber_lane{lane}"] = symbol_map[lane]
                symbol_data.append(symbol_item)

            if uce_value is not None:
                uce_data.append({"pod": port, "value": uce_value})

        result_data: Dict[str, Any] = {
            "LogFile": log_file_path,
            "ScopeType": "ib_switch" if self.device_type == "ib" else "std_switch",
            "CreateTime": datetime.now().isoformat(),
            "UUID": str(uuid.uuid4())
        }

        if ce_data:
            result_data["ce_max"] = {"data": ce_data}
        if symbol_data:
            result_data["symbol_ber"] = {"data": symbol_data}
        if uce_data:
            result_data["uce"] = {"data": uce_data}

        if len(result_data) <= 4:  # 仅有基础字段时说明无有效数据
            print("链路质量数据结构为空，跳过推送")
            return

        stream_key = "ib_link_quality" if self.device_type == "ib" else "std_link_quality"
        pushed = self.push_to_redis(
            log_name,
            0,
            "link_quality",
            "",
            result_data,
            stream_key,
            unified_task_id,
            step=step
        )
        if pushed:
            print(f"✅ 成功推送射手链路质量数据到管理节点Redis - {stream_key}")
        else:
            print(f"❌ 推送射手链路质量数据到管理节点Redis失败 - {stream_key}")

    def push_ca_link_quality_metrics(
        self,
        log_name: str,
        log_file_path: str,
        ca_link_quality_metrics: Dict[str, Dict[str, Dict[str, Any]]],
        unified_task_id: str,
        step: int,
    ):
        """单独推送天龙（网卡）链路质量数据。"""
        if not ca_link_quality_metrics:
            print("未收集到天龙链路质量数据，跳过推送")
            return

        # 按网卡分组组织数据
        for nic in sorted(ca_link_quality_metrics.keys()):
            nodes_data = ca_link_quality_metrics[nic]
            
            ce_data = []
            symbol_data = []
            uce_data = []

            for node_ip in sorted(nodes_data.keys()):
                data = nodes_data[node_ip]
                ce_map = data.get("ce_max", {})
                symbol_map = data.get("symbol_ber", {})
                uce_value = data.get("uce")

                # 构建ce_max数据
                if ce_map:
                    ce_item: Dict[str, Any] = {
                        "node_ip": node_ip,
                        "nic": nic
                    }
                    for lane in sorted(ce_map.keys()):
                        ce_item[f"ce_max_lane{lane}"] = ce_map[lane]
                    ce_data.append(ce_item)

                # 构建symbol_ber数据
                if symbol_map:
                    symbol_item: Dict[str, Any] = {
                        "node_ip": node_ip,
                        "nic": nic
                    }
                    for lane in sorted(symbol_map.keys()):
                        symbol_item[f"symbol_ber_lane{lane}"] = symbol_map[lane]
                    symbol_data.append(symbol_item)

                # 构建uce数据
                if uce_value is not None:
                    uce_data.append({
                        "node_ip": node_ip,
                        "nic": nic,
                        "value": uce_value
                    })

            # 为每个网卡推送数据
            result_data: Dict[str, Any] = {
                "LogFile": log_file_path,
                "ScopeType": "ib_nic",
                "CreateTime": datetime.now().isoformat(),
                "UUID": str(uuid.uuid4()),
                "nic": nic
            }

            if ce_data:
                result_data["ce_max"] = {"data": ce_data}
            if symbol_data:
                result_data["symbol_ber"] = {"data": symbol_data}
            if uce_data:
                result_data["uce"] = {"data": uce_data}

            if len(result_data) <= 5:  # 仅有基础字段时说明无有效数据
                print(f"天龙 {nic} 链路质量数据结构为空，跳过推送")
                continue

            stream_key = "ib_nic_link_quality"
            pushed = self.push_to_redis(
                log_name,
                0,
                f"天龙链路质量数据({nic})",
                "",
                result_data,
                stream_key,
                unified_task_id,
                step=step
            )
            if pushed:
                print(f"✅ 成功推送天龙 {nic} 链路质量数据到管理节点Redis - {stream_key}")
            else:
                print(f"❌ 推送天龙 {nic} 链路质量数据到管理节点Redis失败 - {stream_key}")

    def parse_error_line(self, line: str, log_file_path: str, scopeType: str) -> Optional[dict]:
        """
        解析异常行信息
        :param line: 异常行
        :param log_file_path: 日志文件路径
        :return: 异常信息字典
        """
        # 按逗号分割
        parts = line.split(',')
        if len(parts) < 2:
            print(f"异常行格式不正确: {line}")
            return None

        # 提取error_type（第一个逗号前的部分）
        error_type = parts[0].strip()

        # 提取error_desc（第一个逗号后的部分）
        error_desc = ','.join(parts[1:]).strip()

        # 获取日志文件完整路径
        log_name = log_file_path

        error_info = {
            'uuid': str(uuid.uuid4()),
            'resource_id': None,  # 暂时不填
            'scope_type': scopeType,
            'pod': None,
            'error_type': error_type,
            'expected_value': None,
            'actual_value': None,
            'error_desc': error_desc,
            'log_name': log_name,
            'create_time': datetime.now().isoformat()
        }

        return error_info

    def parse_switch_info(self, content: str) -> Optional[dict]:
        """
        解析IB交换机基础信息
        :param content: 日志文件内容
        :return: 交换机信息字典
        """
        try:
            # 查找fwinfo部分
            if 'fwinfo:' not in content:
                print("未找到fwinfo信息")
                return None

            # 提取fwinfo部分
            fwinfo_start = content.find('fwinfo:')
            fwinfo_end = content.find('\n\n', fwinfo_start)
            if fwinfo_end == -1:
                fwinfo_end = len(content)

            fwinfo_content = content[fwinfo_start:fwinfo_end]

            # 解析各个字段
            switch_info = {}
            lines = fwinfo_content.split('\n')

            for line in lines:
                line = line.strip()
                if line.startswith('- ') and ':' in line:
                    # 解析格式: - MACAddress: 40:92:49:1d:87:dd
                    key_value = line[2:]  # 去掉 "- "
                    if ':' in key_value:
                        key, value = key_value.split(':', 1)
                        switch_info[key.strip()] = value.strip()

            if not switch_info:
                print("未能解析到有效的交换机信息")
                return None

            print("解析到的IB交换机信息:")
            for key, value in switch_info.items():
                print(f"  {key}: {value}")

            return switch_info

        except Exception as e:
            print(f"解析交换机信息失败: {e}")
            return None

    def parse_nic_info(self, content: str, info_type: str) -> Optional[dict]:
        """
        解析网络信息（chipid或guid）
        :param content: 日志文件内容
        :param info_type: 信息类型 ('chipid' 或 'guid')
        :return: 网络信息字典
        """
        try:
            # 查找对应的信息部分
            section_name = f"天龙{info_type}:"
            if section_name not in content:
                print(f"未找到天龙{info_type}信息")
                return None

            # 提取对应部分
            info_start = content.find(section_name)

            # 查找下一个部分或文件结尾
            if info_type == 'chipid':
                # chipid部分在guid之前
                info_end = content.find('天龙guid:', info_start)
            else:
                # guid部分在最后
                info_end = content.find('\n\n', info_start)

            if info_end == -1:
                info_end = len(content)

            info_content = content[info_start:info_end]

            # 解析各个字段
            info_dict = {}
            lines = info_content.split('\n')

            for line in lines:
                line = line.strip()
                if line.startswith('- ') and ' -> ' in line:
                    # 解析格式: - 172.16.100.77_shca_1_chipid -> 3Z0003200614
                    # 或: - 172.16.100.77_shca_1_guid -> 0xe508e8611a498ec4
                    key_value = line[2:]  # 去掉 "- "
                    if ' -> ' in key_value:
                        key, value = key_value.split(' -> ', 1)
                        info_dict[key.strip()] = value.strip()

            if not info_dict:
                print(f"未能解析到有效的{info_type}信息")
                return None

            print(f"解析到的天龙{info_type}信息:")
            for key, value in info_dict.items():
                print(f"  {key}: {value}")

            return info_dict

        except Exception as e:
            print(f"解析{info_type}信息失败: {e}")
            return None

    def parse_temperature_data(self, lines: list) -> list:
        """
        解析温度数据的公用方法
        :param lines: 日志文件的所有行
        :return: 温度数据列表
        """
        temperature_data = []

        # 温度解析变量
        in_cable_temp_section = False
        in_port_temp_section = False
        in_ca_temp_section = False
        current_ca_nic = ""  # 当前天龙网卡类型 (shca_0, shca_1 或 shca_2)

        print("开始解析温度数据...")

        for line in lines:
            line = line.strip()
            if not line:  # 跳过空行
                continue

            # 温度信息解析逻辑
            if "线缆温度:" in line:
                in_cable_temp_section = True
                in_port_temp_section = False
                in_ca_temp_section = False
                print("✅ 发现线缆温度标记，开始解析线缆温度信息")
            elif "交换模块温度:" in line or "射手端口P[" in line and "模块温度:" in line:
                in_cable_temp_section = False
                in_port_temp_section = True
                in_ca_temp_section = False
                print("✅ 发现交换模块温度标记，开始解析交换模块温度信息")
            elif "天龙温度:" in line:
                in_cable_temp_section = False
                in_port_temp_section = False
                in_ca_temp_section = True
                print("✅ 发现天龙温度标记，开始解析天龙温度信息")
            elif "天龙shca_0温度检查:" in line:
                in_cable_temp_section = False
                in_port_temp_section = False
                in_ca_temp_section = True
                current_ca_nic = "shca_0"
                print("✅ 发现天龙shca_0温度标记，开始解析天龙shca_0温度信息")
            elif "天龙shca_1温度检查:" in line:
                in_cable_temp_section = False
                in_port_temp_section = False
                in_ca_temp_section = True
                current_ca_nic = "shca_1"
                print("✅ 发现天龙shca_1温度标记，开始解析天龙shca_1温度信息")
            elif "天龙shca_2温度检查:" in line:
                in_cable_temp_section = False
                in_port_temp_section = False
                in_ca_temp_section = True
                current_ca_nic = "shca_2"
                print("✅ 发现天龙shca_2温度标记，开始解析天龙shca_2温度信息")
            elif in_cable_temp_section and 'sw P[' in line and 'cable_temp' in line:
                # 解析线缆温度信息
                # 格式: sw P[1] cable_temp 40.559 或 - sw P[1] cable_temp 40.559
                print(f"�� 检查线缆温度行: {line}")
                temp_match = re.search(r'P\[(\d+)\]\s+cable_temp\s+([\d.]+)', line)
                if temp_match:
                    pod = temp_match.group(1)
                    value = temp_match.group(2)

                    temp_info = {
                        'pod': pod,
                        'value': value,
                        'type': 'cable_temp'
                    }
                    temperature_data.append(temp_info)
                    print(f"✅ 解析到线缆温度信息: 端口{pod}, cable_temp={value}")
                else:
                    print(f"❌ 无法解析线缆温度行: {line}")
            elif in_port_temp_section and 'sw P[' in line and 'temp' in line and not 'cable_temp' in line:
                # 解析交换机端口温度信息
                # 格式: sw P[1] temp 44℃ 或 - sw P[1] temp 44℃
                print(f"�� 检查端口温度行: {line}")
                temp_match = re.search(r'P\[(\d+)\]\s+temp\s+([\d.]+[°℃]?)', line)
                if temp_match:
                    pod = temp_match.group(1)
                    value = temp_match.group(2)

                    temp_info = {
                        'pod': pod,
                        'value': value,
                        'type': 'port_temp'
                    }
                    temperature_data.append(temp_info)
                    print(f"✅ 解析到端口温度信息: 端口{pod}, temp={value}")
                else:
                    print(f"❌ 无法解析端口温度行: {line}")
            elif in_ca_temp_section and 'shca_' in line:
                # 解析天龙网卡温度信息 - 支持多种格式
                print(f"�� 检查天龙温度行: {line}")
                
                # 格式1: 172.16.100.78_shca_1_temp -> 44°C 或 - 172.16.100.78_shca_1_temp -> 44°C
                ca_temp_match = re.search(r'(\d+\.\d+\.\d+\.\d+)_(shca_\d+)_temp\s*->\s*([\d.]+[°℃])', line)
                if ca_temp_match:
                    node_ip = ca_temp_match.group(1)
                    nic = ca_temp_match.group(2)
                    value = ca_temp_match.group(3)

                    temp_info = {
                        'node_ip': node_ip,
                        'nic': nic,
                        'value': value,
                        'type': 'ca_temp'
                    }
                    temperature_data.append(temp_info)
                    print(f"✅ 解析到天龙温度信息: {node_ip} {nic}, temp={value}")
                else:
                    # 格式2: shca_0 temp 44°C 或 - shca_0 temp 44°C
                    ca_temp_match2 = re.search(r'\s*(shca_\d+)\s+temp\s+([\d.]+[°℃])', line)
                    if ca_temp_match2:
                        nic = ca_temp_match2.group(1)
                        value = ca_temp_match2.group(2)

                        temp_info = {
                            'nic': nic,
                            'value': value,
                            'type': 'ca_temp'
                        }
                        temperature_data.append(temp_info)
                        print(f"✅ 解析到天龙温度信息: {nic}, temp={value}")
                    else:
                        print(f"❌ 无法解析天龙温度行: {line}")

        print(f"�� 温度解析完成，共解析到 {len(temperature_data)} 条温度数据")
        print(f"�� 按类型统计:")
        cable_count = len([t for t in temperature_data if t['type'] == 'cable_temp'])
        port_count = len([t for t in temperature_data if t['type'] == 'port_temp'])
        ca_count = len([t for t in temperature_data if t['type'] == 'ca_temp'])
        print(f"  - 线缆温度: {cable_count} 条")
        print(f"  - 交换模块温度: {port_count} 条")
        print(f"  - 天龙网卡温度: {ca_count} 条")

        return temperature_data

    def add_temperature_to_result(self, result_data: dict, temperature_data: list):
        """
        将温度信息添加到结果数据中
        :param result_data: 结果数据字典
        :param temperature_data: 温度数据列表
        """
        if temperature_data:
            # 按类型分组温度数据
            cable_temps = [t for t in temperature_data if t['type'] == 'cable_temp']
            port_temps = [t for t in temperature_data if t['type'] == 'port_temp']
            ca_temps = [t for t in temperature_data if t['type'] == 'ca_temp']

            # 添加线缆温度信息 - 改为数组格式，去掉单位
            if cable_temps:
                result_data["cable_temp"] = {
                    "unit": "℃",
                    "data": []
                }
                for temp in cable_temps:
                    # 去掉温度值中的单位（°C、℃等）
                    value = temp['value']
                    if '°' in value or '℃' in value:
                        # 提取数字部分
                        import re
                        number_match = re.search(r'([\d.]+)', value)
                        if number_match:
                            value = number_match.group(1)

                    result_data["cable_temp"]["data"].append({
                        "pod": int(temp['pod']),
                        "value": value
                    })

            # 添加交换模块温度信息 - 改为数组格式，去掉单位
            if port_temps:
                result_data["temp"] = {
                    "unit": "℃",
                    "data": []
                }
                for temp in port_temps:
                    # 去掉温度值中的单位（°C、℃等）
                    value = temp['value']
                    if '°' in value or '℃' in value:
                        # 提取数字部分
                        import re
                        number_match = re.search(r'([\d.]+)', value)
                        if number_match:
                            value = number_match.group(1)

                    result_data["temp"]["data"].append({
                        "pod": int(temp['pod']),
                        "value": value
                    })

            # 添加天龙网卡温度信息 - 改为数组格式，去掉单位
            if ca_temps:
                result_data["shca_temp"] = {
                    "unit": "℃",
                    "data": []
                }
                for temp in ca_temps:
                    # 去掉温度值中的单位（°C、℃等）
                    value = temp['value']
                    if '°' in value or '℃' in value:
                        # 提取数字部分
                        import re
                        number_match = re.search(r'([\d.]+)', value)
                        if number_match:
                            value = number_match.group(1)

                    # 构建温度数据，处理可能缺少node_ip的情况
                    # 如果有node_ip字段，使用实际值，否则使用默认值"first"
                    temp_data = {
                        "node": temp.get('node_ip', 'first_node'),
                        "ib_nic": temp['nic'],
                        "value": value
                    }

                    result_data["shca_temp"]["data"].append(temp_data)

    def parse_std_switch_info(self, content: str) -> Optional[dict]:
        """
        解析标准交换机基础信息
        :param content: 日志文件内容
        :return: 交换机信息字典
        """
        try:
            # 查找fwinfo部分
            if 'fwinfo:' not in content:
                print("未找到fwinfo信息")
                return None

            # 提取fwinfo部分
            fwinfo_start = content.find('fwinfo:')
            fwinfo_end = content.find('\n\n', fwinfo_start)
            if fwinfo_end == -1:
                fwinfo_end = len(content)

            fwinfo_content = content[fwinfo_start:fwinfo_end]

            # 解析各个字段
            switch_info = {}
            lines = fwinfo_content.split('\n')

            for line in lines:
                line = line.strip()
                if line.startswith('- ') and ':' in line:
                    # 解析格式: - MACAddress: 24:9d:2a:90:00:09
                    key_value = line[2:]  # 去掉 "- "
                    if ':' in key_value:
                        key, value = key_value.split(':', 1)
                        switch_info[key.strip()] = value.strip()

            if not switch_info:
                print("未能解析到有效的标准交换机信息")
                return None

            print("解析到的标准交换机信息:")
            for key, value in switch_info.items():
                print(f"  {key}: {value}")

            return switch_info

        except Exception as e:
            print(f"解析标准交换机信息失败: {e}")
            return None

    def push_to_redis(self, log_name: str, code: int, reason: str, message: str, result_data: Dict[str, Any],
                      stream_key: str, task_id: str = None, step: int = None):
        """
        通用的Redis推送方法
        :param log_name: 日志文件名
        :param code: 状态码 (0成功, 1失败)
        :param reason: 原因
        :param message: 消息
        :param result_data: 结果数据
        :param stream_key: Redis stream的key
        :param task_id: 统一的task ID（可选）
        :param step: step值（可选，如果不提供则从文件名中提取）
        """
        try:
            # 如果没有提供step值，尝试从文件名中提取
            if step is None:
                try:
                    # 尝试从文件名中提取数字
                    filename_without_ext = log_name.split('.')[0]
                    # 提取文件名中的数字部分
                    import re
                    number_match = re.search(r'\d+', filename_without_ext)
                    if number_match:
                        step = int(number_match.group())
                    else:
                        # 如果无法提取数字，使用默认值
                        step = 1
                except (ValueError, IndexError):
                    # 如果提取失败，使用默认值
                    step = 1

            # 根据step获取对应的benchmark名称
            benchmark_name = self.benchmark_mapping.get(step, f'{self.device_type}_switch_test')

            if task_id is None:
                task_id = f"SUGON-{str(uuid.uuid4())}"
            node_name = f"{self.sn_number}:"

            # 从环境中拿到交换机sn号,暂时先写死
            # node_name = os.environ.get('NODE_NAME', 'IBTEST2025072601:')
            # # node_name = os.environ.get('NODE_NAME', 'STDSWT2025090401:')
            # if self.device_type == "ib":
            #     node_name = os.environ.get('NODE_NAME', 'IBTEST2025072601:')
            # else:  # std
            #     node_name = os.environ.get('NODE_NAME', 'STDSWT2025090401:')

            if log_name not in self.sent_start_events:
                # 创建BASE_NODE_START事件
                benchmark_event_start = {
                    "event": "BASE_NODE_START",
                    "task": task_id,
                    "node": node_name,
                    "benchmark": benchmark_name,  # 使用映射的测试项名字
                    "node_st": time.time(),
                    "code": code,
                }

                if redis_utils.connect_redis():
                    if redis_utils.push_to_stream('clus_bench_stream', stream_key, benchmark_event_start):
                        print(f"✅ 推送BASE_NODE_START事件成功")
                        # 标记该日志文件已发送过BASE_NODE_START事件
                        self.sent_start_events.add(log_name)
                    else:
                        print(f"❌ 推送BASE_NODE_START事件失败")
                    redis_utils.close_redis()
                else:
                    print("❌ Redis连接失败，跳过BASE_NODE_START事件推送")

            # 推送BASE_BENCH_STEP事件
            benchmark_event = {
                "event": "BASE_BENCH_STEP",
                "task": task_id,
                "node": node_name,
                "benchmark": benchmark_name,  # 使用映射的测试项名字
                "step": step,
                "code": code,
                "reason": reason,
                "message": message,
                "result": result_data
            }

            print("推送的benchmark_event:", json.dumps(benchmark_event, indent=2, ensure_ascii=False))

            # 连接Redis
            if not redis_utils.connect_redis():
                print("❌ Redis连接失败，跳过推送")
                return False

            # 推送到Redis
            if redis_utils.push_to_stream('clus_bench_stream', stream_key, benchmark_event):
                print(f"✅ 推送{stream_key}成功")

                # 检查是否是最后一个step，如果是则发送BASE_BENCH_FINISH事件
                max_step = 10 if self.device_type == "ib" else 6
                if step == max_step:
                    benchmark_event_finish = {
                        "event": "BASE_BENCH_FINISH",
                        "task": task_id,
                        "node": node_name,
                        "benchmark": benchmark_name,
                        "node_et": time.time(),
                        "code": code,
                    }

                    print("推送的benchmark_event_finish:",
                          json.dumps(benchmark_event_finish, indent=2, ensure_ascii=False))

                    if redis_utils.push_to_stream('clus_bench_stream', stream_key, benchmark_event_finish):
                        print(f"✅ 推送BASE_BENCH_FINISH事件成功")
                    else:
                        print(f"❌ 推送BASE_BENCH_FINISH事件失败")

                return True
            else:
                print(f"❌ 推送{stream_key}失败")
                return False

        except Exception as e:
            print(f"❌ 推送过程中发生异常: {e}")
            return False
        finally:
            redis_utils.close_redis()




def print_usage():
    """打印使用说明"""
    print("IB交换机日志解析工具")
    print("使用方法: python gv_ib_switch_parser.py <step> -S <sn号> [-f <文件名> | -d <目录名>] [-d <device>]")
    print("参数说明:")
    print("  <step>      : 日志文件数字 (1-10)")
    print("  -S <sn号>   : 指定交换机SN号 (必填)")
    print("  -f <文件名> : 指定具体的日志文件路径")
    print("  -d <目录名> : 指定日志文件所在目录")
    print("  -d <device> : 指定设备类型 (ib: IB交换机, std: 标准交换机)")
    print("")
    print("示例:")
    print("  python gv_ib_switch_parser.py 1 -S IBTEST2025072601 -d ib")
    print("  python gv_ib_switch_parser.py 2 -S STDSWT2025090401 -d /path/to/logs/ -d ib")
    print("  python gv_ib_switch_parser.py 3 -S CUSTOM_SN_001 -f /path/to/specific/file.out -d std")
    print("  python gv_ib_switch_parser.py 4 -S IBTEST2025072601 -d /opt/gridview/warehouse/aging/ -d ib")
    print("")
    print("注意:")
    print("  - -S 参数必填，用于指定交换机SN号")
    print("  - 如果不指定 -f 或 -d，默认使用当前目录")
    print("  - 使用 -d 时，会在指定目录下查找对应的映射文件")
    print("  - 使用 -f 时，会直接处理指定的文件")
    print("  - 设备类型默认为 ib (IB交换机)")
    print("  - std 为标准交换机，使用不同的解析逻辑")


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

def main():
    """主函数"""
    print("开始执行交换机日志解析...")

    # 检查命令行参数
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    print("开始解析...")
    try:
        # 获取数字参数
        number = int(sys.argv[1])
        print(f"处理日志文件: {number}.out")

        # 检查数字范围
        if number < 1 or number > 10:
            print("错误: 数字参数必须在1-10之间")
            sys.exit(1)

        # 解析可选参数
        log_path = None
        device_type = "ib"  # 默认为IB交换机
        sn_number = None  # SN号参数，必填
        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == '-S' and i + 1 < len(sys.argv):
                # 指定SN号 (必填)
                sn_number = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '-f' and i + 1 < len(sys.argv):
                # 指定具体文件
                log_path = sys.argv[i + 1]
                if not os.path.isfile(log_path):
                    print(f"错误: 文件不存在: {log_path}")
                    sys.exit(1)
                i += 2
            elif sys.argv[i] == '-d' and i + 1 < len(sys.argv):
                # 检查下一个参数是目录路径还是设备类型
                next_arg = sys.argv[i + 1]
                if next_arg in ['ib', 'std']:
                    # 这是设备类型参数
                    device_type = next_arg
                    i += 2
                else:
                    # 这是目录路径参数
                    log_path = next_arg
                    if not os.path.isdir(log_path):
                        print(f"错误: 目录不存在: {log_path}")
                        sys.exit(1)
                    i += 2
            else:
                print(f"错误: 未知参数: {sys.argv[i]}")
                print_usage()
                sys.exit(1)

        # 检查SN号是否提供
        if sn_number is None:
            print("错误: -S 参数是必填的，请指定交换机SN号")
            print_usage()
            sys.exit(1)

        # 创建解析器并处理日志文件
        parser = SwitchLogParser(device_type, sn_number)  # 传递SN号
        parser.process_log_by_number(number, log_path)

    except ValueError:
        print("错误: 第一个参数必须是数字")
        print_usage()
        sys.exit(1)
    except Exception as e:
        print(f"程序执行失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
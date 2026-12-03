#!/usr/bin/env python
# -*- coding: utf-8 -*-
#"""
#文件解密器（二进制模式）
#用法: python decrypt_file.py <密文文件> <密钥文件> [输出文件]
#"""

import sys
import os

sys.path.append(os.path.dirname(__file__))
import dAES_chaos as dAES

def decrypt_file(cipher_file, key_file, output_file=None):
    if output_file is None:
        # 自动生成输出文件名
        if cipher_file.endswith('.enc'):
            output_file = cipher_file[:-4] + ".dec"
        else:
            output_file = cipher_file + ".dec"

    # 读取密钥
    with open(key_file, 'r') as f:
        key_hex = f.read().strip()
    key = dAES.hexToKey(key_hex)

    # 读取密文
    with open(cipher_file, 'rb') as f:
        ciphertext = f.read()

    # 解密
    plaintext = dAES.decrypt_to_bytes(ciphertext, key)

    # 保存
    with open(output_file, 'wb') as f:
        f.write(plaintext)

    print(f"✅ 解密完成: {output_file} ({len(plaintext)} 字节)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python decrypt_file.py <密文文件> <密钥文件> [输出文件]")
        sys.exit(1)
    decrypt_file(*sys.argv[1:4])
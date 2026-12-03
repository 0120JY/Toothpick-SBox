#!/usr/bin/env python
# -*- coding: utf-8 -*-
#"""
#文件加密器（二进制模式）
#用法: python encrypt_file.py <输入文件> [输出密文] [输出密钥]
#"""

import sys
import os
import uuid

sys.path.append(os.path.dirname(__file__))
import dAES_chaos as dAES

def encrypt_file(input_file, output_cipher=None, output_key=None):
    if output_cipher is None:
        output_cipher = input_file + ".enc"
    if output_key is None:
        output_key = "key.txt"

    # 读取明文
    with open(input_file, 'rb') as f:
        plaintext = f.read()
    print(f"明文长度: {len(plaintext)} 字节")

    # 生成随机密钥
    key_hex = uuid.uuid4().hex + uuid.uuid4().hex
    key = dAES.hexToKey(key_hex)

    # 加密
    ciphertext = dAES.encrypt_to_bytes(plaintext, key)

    # 保存
    with open(output_cipher, 'wb') as f:
        f.write(ciphertext)
    with open(output_key, 'w') as f:
        f.write(key_hex)

    print(f"✅ 密文: {output_cipher} ({len(ciphertext)} 字节)")
    print(f"✅ 密钥: {output_key}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python encrypt_file.py <输入文件> [输出密文] [输出密钥]")
        sys.exit(1)
    encrypt_file(*sys.argv[1:4])
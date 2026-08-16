# Toothpick-SBox

基于自研混沌映射的 S 盒生成与分析工具

## 项目简介

本项目实现了一种基于自研混沌映射的 S 盒生成算法，集成了非线性度、差分分布、SAC、BIC 等标准密码学指标测试，并提供基于 S 盒的文件加解密演示工具。

## 项目结构

- chaos_model.py：混沌模型核心实现
- sbox_optimized.py：S 盒生成 + 安全指标测试
- diffusion_test.py：扩散特性测试
- encrypt_file.py：文件加密工具
- decrypt_file.py：文件解密工具
- test_encrypt_decrypt.py：加解密验证脚本
- Toothpick-SBox.pyproj：VS 项目配置文件

## 模块说明

chaos_model.py：混沌映射模型本体，不是经典映射，自研的。

sbox_optimized.py：从混沌序列生成 S 盒，并计算非线性度、差分分布、SAC、BIC 等指标。

diffusion_test.py：检验混沌模型的 PRNG 能力，结论为不适合用于流密码。

encrypt_file.py：基于 S 盒的文件加密程序。

decrypt_file.py：对应加密工具的逆操作，用于还原原始文件。

test_encrypt_decrypt.py：验证加密后解密能否完整还原原始文件。

Toothpick-SBox.pyproj：Visual Studio 2022 项目配置文件。

## 环境要求

- Python 3.12

## 安装与使用

克隆项目：

git clone https://github.com/0120JY/Toothpick-SBox.git
cd Toothpick-SBox

生成 S 盒并输出指标：

python sbox_optimized.py

测试扩散特性：

python diffusion_test.py

文件加解密演示：

python encrypt_file.py input.txt encrypted.dat
python decrypt_file.py encrypted.dat output.txt
python test_encrypt_decrypt.py

## 许可证

本项目采用 MIT License 进行许可。

作者：0120JY
项目地址：https://github.com/0120JY/Toothpick-SBox

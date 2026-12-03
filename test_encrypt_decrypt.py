import dAES_chaos as dAES
import os

# 1. 生成随机密钥
key_hex = os.urandom(32).hex()
key = dAES.hexToKey(key_hex)

# 2. 保存密钥到文件
with open("key.txt", "w") as f:
    f.write(key_hex)
print(f"密钥已保存: key.txt")
print(f"密钥 (hex): {key_hex}\n")

# 3. 明文
plain = b"Hello binary world! This is a test message."
print(f"原文: {plain}\n")

# 4. 加密
cipher = dAES.encrypt_to_bytes(plain, key)
print(f"密文 (hex): {cipher.hex()}\n")

# 5. 保存密文
with open("cipher.bin", "wb") as f:
    f.write(cipher)
print(f"密文已保存: cipher.bin\n")

# 6. 解密验证
decrypted = dAES.ofb_decrypt_bytes(cipher, key)
print(f"解密: {decrypted}\n")

if plain == decrypted:
    print("✅ 加解密成功")
else:
    print("❌ 加解密失败")
import subprocess

def run(cmd):
    subprocess.run(cmd,check=True)

run(["openssl","genrsa","-out","ca.key","4096"])
run(["openssl","req","-x509","-new","-nodes","-key","ca.key","-sha256","-subj","/C=IN/ST=TAMILNADU/L=COIMBATORE/O=PSG/CN=CA","-days","365","-out","ca.crt"])

import subprocess

def run(cmd):
    subprocess.run(cmd,check=True)

#create key,csr,crt

run(["openssl","genrsa","-out","server.key","2048"])
run(["openssl","genrsa","-out","client.key","2048"])

run(["openssl","req","-new","-key","server.key","-subj","/C=IN/ST=TAMILNADU/L=COIMBATORE/O=PSG/CN=server","-out","server.csr"])
run(["openssl","req","-new","-key","client.key","-subj","/C=IN/ST=TAMILNADU/L=COIMBATORE/O=PSG/CN=client","-out","client.csr"])

run(["openssl","x509","-req","-in","server.csr","-CA","ca.crt","-CAkey","ca.key","-CAcreateserial","-out","server.crt","-days","200"])
run(["openssl","x509","-req","-in","client.csr","-CA","ca.crt","-CAkey","ca.key","-CAcreateserial","-out","client.crt","-days","200"])

run(["openssl","rsa","-in","server.key","-pubout","-out","server.pem"])
run(["openssl","rsa","-in","client.key","-pubout","-out","client.pem"])

run(["openssl","rand","-out","aes.key","32"])

import subprocess
import ssl
import socket

def run(cmd):
    return subprocess.run(cmd,check=True,capture_output=True)

def aes_encrypt(plaintext: str) -> bytes:
    """Encrypt plaintext using AES-256-CBC and return ciphertext bytes."""
    with open("plain1.txt", "wb") as f:
        f.write(plaintext.encode())
    
    result = run([
        "openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-salt",
        "-in", "plain1.txt", "-pass", "file:aes.key"
    ])
    return result.stdout  # stdout now contains the encrypted bytes

def aes_decrypt(ciphertext: bytes) -> str:
    """Decrypt ciphertext bytes using AES-256-CBC and return plaintext string."""
    with open("cipher1.bin", "wb") as f:
        f.write(ciphertext)
    
    result = run([
        "openssl", "enc", "-aes-256-cbc", "-d", "-pbkdf2",
        "-in", "cipher1.bin", "-pass", "file:aes.key"
    ])
    return result.stdout.decode()  # stdout now contains decrypted text


def rsa_encrypt(message):
    with open("plain1.txt","wb") as f:
        f.write(message.encode())
    result=run(["openssl","rsautl","-encrypt","-in","plain1.txt","-inkey","server.pem","-pubin"])
    return result.stdout

def rsa_decrypt(message):
    with open("cipher1.bin","wb") as f:
        f.write(message)
    result=run(["openssl","rsautl","-decrypt","-in","cipher1.bin","-inkey","client.key"])
    return result.stdout.decode()


host="127.0.0.1"
port=64121
print(ssl._DEFAULT_CIPHERS)
context=ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
context.load_cert_chain(certfile="client.crt",keyfile="client.key")
context.load_verify_locations(cafile="ca.crt")
context.check_hostname=False
context.set_ciphers("ECDHE-RSA-AES256-GCM-SHA384")

with socket.create_connection((host,port)) as sock:
    with context.wrap_socket(sock,server_hostname=host) as ssock:

        while True:
            msg=input("Enter message:")
            if (msg=='exit'):
                break
            ssock.sendall(rsa_encrypt(msg))
            server_msg=ssock.recv(2048)
            if (not server_msg):
                break
            print("Server message",rsa_decrypt(server_msg))

import subprocess
import os
import ssl
import socket

def run(cmd):
    return subprocess.run(cmd,check=True,capture_output=True)
    

def rsa_encrypt(message):
    with open("plain.txt","wb") as f:
        f.write(message.encode())
    
    result=run(["openssl","rsautl","-encrypt","-in","plain.txt","-pubin","-inkey","client.pem"])
    return result.stdout

def rsa_decrypt(message):
    with open("cipher.bin","wb") as f:
        f.write(message)
    result=run(["openssl","rsautl","-decrypt","-in","cipher.bin","-inkey","server.key"])
    return result.stdout.decode()

host="127.0.0.1"
port=64121
context=ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
context.load_cert_chain(certfile='server.crt',keyfile='server.key')
context.load_verify_locations(cafile='ca.crt')
context.verify_mode=ssl.CERT_REQUIRED

print(ssl._DEFAULT_CIPHERS)
context.set_ciphers("ECDHE-RSA-AES256-GCM-SHA384")

with socket.socket(socket.AF_INET,socket.SOCK_STREAM,0) as sock:
    sock.bind((host,port))
    sock.listen(5)

    with context.wrap_socket(sock,server_side=True) as ssock:
        conn,addr=ssock.accept()
        while True:
            client_msg=conn.recv(2048)
            if (not client_msg):
                break
            client_msg=rsa_decrypt(client_msg)
            print("Client message ",client_msg)

            msg=input("Enter msg")
            if (msg=='exit'):
                break
            conn.sendall(rsa_encrypt(msg))
#openssl list -commands
# man openssl-req
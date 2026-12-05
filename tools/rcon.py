# Minimal RCON client. Usage: python rcon.py <password> <command> [command ...]  (port from RCON_PORT, default 25598)
import os,socket,struct,sys
s=socket.create_connection(("127.0.0.1",int(os.environ.get("RCON_PORT","25598"))),10)
def pk(i,t,b):
    d=struct.pack('<ii',i,t)+b.encode()+b'\0\0'; s.sendall(struct.pack('<i',len(d))+d)
    n=struct.unpack('<i',s.recv(4))[0]; r=b''
    while len(r)<n: r+=s.recv(n-len(r))
    return r[8:-2].decode('utf-8','replace')
pk(1,3,sys.argv[1])
for c in sys.argv[2:]: print(c,'->',pk(2,2,c))

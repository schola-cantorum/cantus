"""hostile framing through the real client: processor time the loop is held"""
import asyncio,os,sys,time,random
sys.path.insert(0,os.getcwd())
from tests.tui.loopback import serve
from cantus.tui.client import IntrospectionClient
N=90000; H=b"HTTP/1.1 200 OK\r\n"; C=H+b"transfer-encoding: chunked\r\n\r\n"
A={"spaces nul":H+b"a:"+b" "*N+b"\0\r\n\r\n","tabs vt":H+b"a:"+b"\t"*N+b"\x0b\r\n\r\n","x sp":H+b"a: "+b"x "*(N//2)+b"\0\r\n\r\n","998 sp x repeated":H+b"".join(b"a%d:"%i+b" "*998+b"\0\r\n" for i in range(90))+b"\r\n","998 sp ok repeated":H+b"".join(b"a%d:"%i+b" "*998+b"x\r\n" for i in range(90))+b"\r\n","value then sp":H+b"a: b"+b" "*N+b"\0\r\n\r\n","name":H+b"a"*N+b"\0:\r\n\r\n","no colon sp":H+b" "*N+b"\0\r\n\r\n","reason":b"HTTP/1.1 200 "+b" "*N+b"\0\r\n\r\n","status sp":b"HTTP/1.1"+b" "*N+b"\0\r\n\r\n","folds":H+b"a:\n"+b" \n"*(N//2)+b" \0\r\n\r\n","folds x":H+b"a: b\n"+b" x\n"*(N//3)+b"\r\n","many":H+b"a:\n"*(N//3)+b"\r\n","many cl":H+b"content-length: 2\r\n"*(N//20)+b"\r\n{}","cl commas":H+b"content-length: "+b"2,"*(N//2)+b"2\r\n\r\n{}","te":H+b"transfer-encoding: "+b"x,"*(N//2)+b"\r\n\r\n","chunk sp":C+b"5"+b" "*N+b"\0\r\n","chunk ext":C+b"5;"+b" "*N+b"\0\r\n","trailer":C+b"0\r\na:"+b" "*N+b"\0\r\n\r\n","set-cookie eq":H+b"set-cookie: "+b"a=b;"*(N//4)+b"\r\n\r\n","ctype":H+b"content-type: "+b"a;"*(N//2)+b"\r\ncontent-length: 2\r\n\r\n{}","enc commas":H+b"content-encoding: "+b","*N+b"\r\ncontent-length: 2\r\n\r\n{}","link":H+b"link: "+b"<"*N+b"\r\ncontent-length: 2\r\n\r\n{}","one byte crlf":b"\r\n"*(N//2),"lf":b"\n"*N}
async def main():
    for n,b in A.items():
        async def s(p): await p.request(); await p.send(b)
        async with serve(s) as v:
            c=IntrospectionClient(f"http://127.0.0.1:{v.port}",timeout=1); t=time.thread_time(); r=await c.snapshot(); d=time.thread_time()-t
            print(f"{n:22}{d:6.2f} s  {(r.error or 'ok')[:70]}",flush=True)
asyncio.run(main())

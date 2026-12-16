/* Original freestanding fixture. No connection, bind, send, receive or DNS. */
typedef unsigned u32; typedef unsigned short u16;
__declspec(dllimport) int __stdcall WSAStartup(u16,void*) __asm__("_WSAStartup");
__declspec(dllimport) int __stdcall WSACleanup(void) __asm__("_WSACleanup");
__declspec(dllimport) u32 __stdcall socket(int,int,int) __asm__("_socket");
__declspec(dllimport) int __stdcall closesocket(u32) __asm__("_closesocket");
__declspec(dllimport) u16 __stdcall htons(u16) __asm__("_htons");
__declspec(dllimport) int __stdcall WSAGetLastError(void) __asm__("_WSAGetLastError");
int guest_main(void){
 struct {u32 before; unsigned char data[400];u32 after;} w;
 w.before=0x13572468u; w.after=0x24681357u;
 if(WSAStartup(0x0202,w.data)!=0)return 10;
 if(w.before!=0x13572468u||w.after!=0x24681357u||w.data[0]!=2||w.data[1]!=2)return 11;
 u32 s=socket(2,2,17); /* allocate an unconnected UDP socket */
 if(s==0xffffffffu)return 12;
 if(closesocket(s)!=0)return 13;
 if(closesocket(0xffffffffu)!=-1||WSAGetLastError()!=10038)return 14;
 if(htons(0x1234)!=0x3412)return 15;
 if(WSACleanup()!=0)return 16;
 return 42;
}

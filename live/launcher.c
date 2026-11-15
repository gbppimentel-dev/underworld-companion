/* Hades telemetry launcher. Only redirects the child's standard output.
 * Gameplay executable stays byte-for-byte original in Hades_ThorOriginal.exe. */
#include <windows.h>
#include <wchar.h>
#include <string.h>
static wchar_t framePath[32768], nextPath[32768];
static DWORD WINAPI capture(LPVOID arg) {
 HANDLE pipe=(HANDLE)arg;char chunk[4096],line[524288];DWORD count;size_t used=0;int overflow=0;
 while(ReadFile(pipe,chunk,sizeof(chunk),&count,NULL)&&count) {
  for(DWORD i=0;i<count;i++) {
   char c=chunk[i];
   if(c=='\n') {
    if(!overflow&&used>23&&memcmp(line,"THORLIVE:{\"thorLive\":1,",23)==0) {
     while(used&&line[used-1]=='\r')--used;
     if(line[used-1]=='}') {
      HANDLE f=CreateFileW(nextPath,GENERIC_WRITE,FILE_SHARE_READ,NULL,CREATE_ALWAYS,FILE_ATTRIBUTE_NORMAL,NULL);
      if(f!=INVALID_HANDLE_VALUE){DWORD written=0;BOOL ok=WriteFile(f,line+9,(DWORD)used-9,&written,NULL);CloseHandle(f);
       if(ok&&written==used-9)MoveFileExW(nextPath,framePath,MOVEFILE_REPLACE_EXISTING);}
     }
    }
    used=0;overflow=0;
   } else if(used<sizeof(line))line[used++]=c;else overflow=1;
  }
 }
 return 0;
}
int main(void) {
 wchar_t original[32768], logpath[32768], command[32768];
 DWORD n=GetModuleFileNameW(NULL,original,32768);
 if(!n||n>=32700)return 101;
 wchar_t *name=wcsrchr(original,L'\\');if(!name)return 102;
 *name=0;
 lstrcpyW(logpath,original);lstrcatW(logpath,L"\\..\\Content\\Mods\\ThorLive\\live.json");
 lstrcpyW(framePath,logpath);lstrcpyW(nextPath,logpath);lstrcatW(nextPath,L".next");
 DeleteFileW(framePath);
 lstrcatW(original,L"\\Hades_ThorOriginal.exe");
 const wchar_t *tail=GetCommandLineW();
 if(*tail==L'"'){++tail;while(*tail&&*tail!=L'"')++tail;if(*tail)++tail;}
 else while(*tail&&*tail!=L' '&&*tail!=L'\t')++tail;
 if(wcslen(original)+wcslen(tail)+4>=32768)return 103;
 lstrcpyW(command,L"\"");lstrcatW(command,original);lstrcatW(command,L"\"");lstrcatW(command,tail);
 SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
 HANDLE pipeRead,pipeWrite;
 if(!CreatePipe(&pipeRead,&pipeWrite,&sa,0))return 104;
 SetHandleInformation(pipeRead,HANDLE_FLAG_INHERIT,0);
 STARTUPINFOW si={0};PROCESS_INFORMATION pi={0};si.cb=sizeof(si);si.dwFlags=STARTF_USESTDHANDLES;
 si.hStdInput=GetStdHandle(STD_INPUT_HANDLE);si.hStdOutput=pipeWrite;si.hStdError=GetStdHandle(STD_ERROR_HANDLE);
 BOOL ok=CreateProcessW(original,command,NULL,NULL,TRUE,0,NULL,NULL,&si,&pi);
 CloseHandle(pipeWrite);if(!ok){CloseHandle(pipeRead);return 105;}
 HANDLE reader=CreateThread(NULL,0,capture,pipeRead,0,NULL);
 CloseHandle(pi.hThread);WaitForSingleObject(pi.hProcess,INFINITE);
 if(reader){WaitForSingleObject(reader,250);CancelSynchronousIo(reader);CloseHandle(reader);}
 CloseHandle(pipeRead);DWORD status=106;GetExitCodeProcess(pi.hProcess,&status);CloseHandle(pi.hProcess);return status;
}

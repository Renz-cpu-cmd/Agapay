// Loopback defense preview; settings stay in the owner-protected runtime directory.
const fs=require('node:fs'),path=require('node:path'),{spawn}=require('node:child_process');
const home='C:/Users/Asus/AGAPAY-Defense/station1-20261115',runtime=path.join(home,'web');
const settings=JSON.parse(fs.readFileSync(path.join(home,'private/web-settings.json'),'utf8'));
if(settings.AGAPAY_API_URL!=='http://127.0.0.1:8126'||settings.AGAPAY_WEB_ORIGIN!=='http://127.0.0.1:3036')throw Error('Unexpected defense destination');
const allowed=new Set(['SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','PATH','PATHEXT','TEMP','TMP','APPDATA','LOCALAPPDATA','USERPROFILE','HOMEDRIVE','HOMEPATH','USERNAME','USERDOMAIN','COMPUTERNAME','OS','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS','PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMDATA','ALLUSERSPROFILE']);
const env=Object.fromEntries(Object.entries(process.env).filter(([key])=>allowed.has(key.toUpperCase())));
Object.assign(env,settings,{NODE_ENV:'development'});
const child=spawn(process.execPath,[path.join(runtime,'node_modules/next/dist/bin/next'),'dev',runtime,'--hostname','127.0.0.1','--port','3036','--webpack'],{cwd:runtime,env,stdio:'inherit',windowsHide:true});
fs.writeFileSync(path.join(home,'private/web-process.json'),JSON.stringify({launcher_pid:process.pid,next_cli_pid:child.pid,runtime,api_origin:settings.AGAPAY_API_URL,port:3036},null,2));
child.on('error',()=>process.exit(1));child.on('exit',code=>process.exit(code??1));

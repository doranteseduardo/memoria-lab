// The Node-API bridge is necessary to perform the exact same mmap experiment in Electron.
#include <node_api.h>
#include <sys/mman.h>
#include <unistd.h>
#include <string.h>
#include "../../shared/native/lab.h"
static unsigned char *base=NULL;static size_t length=0,touched=0;
static napi_value invoke(napi_env env,napi_callback_info info){
    napi_value args[3],out;size_t argc=3;char cmd[32];size_t copied=0;int32_t mib=64,percent=25;
    napi_get_cb_info(env,info,&argc,args,NULL,NULL);
    if(argc<1||napi_get_value_string_utf8(env,args[0],cmd,sizeof(cmd),&copied)!=napi_ok){napi_throw_type_error(env,NULL,"command required");return NULL;}
    if(argc>1)napi_get_value_int32(env,args[1],&mib);if(argc>2)napi_get_value_int32(env,args[2],&percent);
    const char *error=NULL;
    if(!strcmp(cmd,"reserve")||!strcmp(cmd,"file")){
        if(mib<1||mib>256)error="Usa de 1 a 256 MiB.";
        else if(base)error="Libera la región antes de reservar otra.";
        else {size_t n=(size_t)mib*1024*1024;void *p=!strcmp(cmd,"file")?lab_file_map(n):mmap(NULL,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);
            if(p==MAP_FAILED)error="mmap falló";else {base=p;length=n;touched=0;}}
    }else if(!strcmp(cmd,"touch")){
        if(!base)error="Reserva memoria primero.";else if(percent<1||percent>100)error="Porcentaje inválido.";
        else {size_t page=sysconf(_SC_PAGESIZE),target=(length*(size_t)percent/100/page)*page;
            for(size_t i=0;i<target;i+=page)((volatile unsigned char*)base)[i]=(unsigned char)(i/page%251+1);
            if(target>touched)touched=target;}
    }else if(!strcmp(cmd,"release")){
        if(base && munmap(base,length))error="munmap falló";else {base=NULL;length=0;touched=0;}
    }else if(strcmp(cmd,"snapshot"))error="Comando desconocido.";
    if(error){napi_throw_error(env,NULL,error);return NULL;}
    napi_create_string_utf8(env,lab_stats(base,length,touched),NAPI_AUTO_LENGTH,&out);return out;
}
static napi_value init(napi_env env,napi_value exports){napi_value fn;napi_create_function(env,"invoke",NAPI_AUTO_LENGTH,invoke,NULL,&fn);napi_set_named_property(env,exports,"invoke",fn);return exports;}
NAPI_MODULE(NODE_GYP_MODULE_NAME,init)

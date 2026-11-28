// Common OS instrumentation, used unchanged in all three hosts (macOS only).
#include "lab.h"
#include <mach/mach.h>
#include <sys/mman.h>
#include <unistd.h>
#include <stdlib.h>
#include <stdio.h>
#include <fcntl.h>
#include <stdint.h>
void *lab_file_map(size_t n) {
    char name[]="/tmp/memoria-lab-XXXXXX";
    int fd=mkstemp(name); if(fd<0)return MAP_FAILED;
    unlink(name); // private, sparse teaching file; cleaned even if the app exits
    if(ftruncate(fd,(off_t)n)){close(fd);return MAP_FAILED;}
    void *p=mmap(NULL,n,PROT_READ|PROT_WRITE,MAP_PRIVATE,fd,0);close(fd);return p;
}
const char *lab_stats(void *base,size_t n,size_t touched) {
    static char json[1024];
    mach_task_basic_info_data_t mem={0}; mach_msg_type_number_t count=MACH_TASK_BASIC_INFO_COUNT;
    int ok=task_info(mach_task_self(),MACH_TASK_BASIC_INFO,(task_info_t)&mem,&count)==KERN_SUCCESS;
    task_events_info_data_t ev={0};count=TASK_EVENTS_INFO_COUNT;
    int events_ok=task_info(mach_task_self(),TASK_EVENTS_INFO,(task_info_t)&ev,&count)==KERN_SUCCESS;
    long ps=sysconf(_SC_PAGESIZE);size_t resident=0;int residency_ok=1;
    if(base && n){size_t pages=(n+ps-1)/ps;unsigned char *v=calloc(pages,1);
        if(!v)residency_ok=0;
        else {if(mincore(base,n,(char*)v))residency_ok=0;else for(size_t i=0;i<pages;i++)if(v[i]&1)resident+=ps;free(v);}}
    snprintf(json,sizeof(json),"{\"pid\":%d,\"pageSize\":%ld,\"reserved\":%zu,\"touched\":%zu,\"residentRegion\":%zu,\"rssMain\":%llu,\"virtualMain\":%llu,\"faults\":%u,\"pageins\":%u,\"metricsOk\":%s,\"residencyOk\":%s}",getpid(),ps,n,touched,resident,(unsigned long long)mem.resident_size,(unsigned long long)mem.virtual_size,ev.faults,ev.pageins,ok&&events_ok?"true":"false",residency_ok?"true":"false");return json;
}

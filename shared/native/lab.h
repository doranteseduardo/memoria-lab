#pragma once
#include <stddef.h>
void *lab_file_map(size_t length);
const char *lab_stats(void *base, size_t length, size_t touched);
int lab_run(const char *path, const char *title);
const char *lab_dispatch(const char *command, int mib, int percent);

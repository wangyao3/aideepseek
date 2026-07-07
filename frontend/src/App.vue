<script setup lang="ts">
import { NConfigProvider, NMessageProvider, zhCN } from "naive-ui"
import AppMain from "./AppMain.vue"
</script>

<template>
  <NConfigProvider :locale="zhCN" :theme="null">
    <NMessageProvider>
      <AppMain />
    </NMessageProvider>
  </NConfigProvider>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  font-family: "Microsoft YaHei", -apple-system, sans-serif;
  background: #f4f6f9;
  overflow: hidden;
}
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #d0dce8; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #b0c4d8; }
</style>

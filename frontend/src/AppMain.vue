<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue"
import {
  NLayout,
  NLayoutHeader,
  NLayoutContent,
  NInput,
  NButton,
  NIcon,
  NSpace,
  NModal,
  NRadioGroup,
  NRadio,
  NCheckbox,
  NEmpty,
  NSpin,
  useMessage,
} from "naive-ui"
import {
  SearchOutline,
  SettingsOutline,
  ClipboardOutline,
} from "@vicons/ionicons5"
import ClipCard from "./components/ClipCard.vue"
import { fetchClips, fetchSettings, updateSettings } from "./api"
import type { ClipItem, Settings } from "./types"

const clips = ref<ClipItem[]>([])
const keyword = ref("")
const loading = ref(false)
const showSettings = ref(false)
const settings = ref<Settings>({ retention_days: 3, auto_start: false })
const message = useMessage()

async function loadClips() {
  loading.value = true
  try {
    clips.value = await fetchClips(keyword.value || undefined)
  } catch {
    message.error("加载失败")
  } finally {
    loading.value = false
  }
}

async function loadSettings() {
  try {
    settings.value = await fetchSettings()
  } catch {
    /* ignore */
  }
}

async function saveSettings() {
  try {
    await updateSettings(settings.value)
    showSettings.value = false
    message.success("设置已保存")
  } catch {
    message.error("保存失败")
  }
}

let refreshTimer: ReturnType<typeof setInterval> | null = null

onMounted(() => {
  loadClips()
  loadSettings()
  refreshTimer = setInterval(loadClips, 2000)
})

onUnmounted(() => {
  if (refreshTimer) clearInterval(refreshTimer)
})

function onClipChanged() {
  loadClips()
}
</script>

<template>
  <NLayout class="app-layout">
    <NLayoutHeader class="app-header" bordered>
      <div class="header-inner">
        <div class="header-left">
          <div class="brand">
            <NIcon size="20" color="#5B7FFF">
              <ClipboardOutline />
            </NIcon>
            <span class="brand-text">历史粘贴板</span>
          </div>
          <div class="badge-count" v-if="clips.length">
            {{ clips.length }}
          </div>
        </div>
        <NButton quaternary circle size="small" @click="showSettings = true" class="settings-btn">
          <template #icon>
            <NIcon size="18" :component="SettingsOutline" />
          </template>
        </NButton>
      </div>
      <div class="search-box">
        <NInput
          v-model:value="keyword"
          placeholder="搜索历史记录..."
          clearable
          size="large"
          @input="loadClips"
        >
          <template #prefix>
            <NIcon :component="SearchOutline" class="search-icon" />
          </template>
        </NInput>
      </div>
    </NLayoutHeader>

    <NLayoutContent class="app-content">
      <div v-if="loading && !clips.length" class="state-loading">
        <NSpin size="large" />
      </div>
      <template v-else-if="clips.length === 0">
        <div class="state-empty">
          <NEmpty description="还没有历史记录">
            <template #extra>
              <p class="empty-hint">复制文字或图片后会自动显示在这里</p>
            </template>
          </NEmpty>
        </div>
      </template>
      <div v-else class="clip-feed">
        <ClipCard
          v-for="item in clips"
          :key="item.id"
          :item="item"
          @changed="onClipChanged"
        />
      </div>
    </NLayoutContent>
  </NLayout>

  <NModal
    v-model:show="showSettings"
    title="设置"
    preset="card"
    style="width: 380px;"
    :mask-closable="false"
    transform-origin="center"
  >
    <div class="settings-body">
      <div class="setting-row">
        <label class="setting-label">保存期限</label>
        <NRadioGroup v-model:value="settings.retention_days">
          <NSpace>
            <NRadio :value="1">1 天</NRadio>
            <NRadio :value="3">3 天</NRadio>
            <NRadio :value="5">5 天</NRadio>
          </NSpace>
        </NRadioGroup>
      </div>
      <div class="setting-row">
        <NCheckbox v-model:checked="settings.auto_start">
          开机时自动启动
        </NCheckbox>
        <p class="setting-desc">启用后将自动注册到系统启动项</p>
      </div>
    </div>
    <template #footer>
      <NSpace justify="end">
        <NButton quaternary @click="showSettings = false">取消</NButton>
        <NButton type="primary" @click="saveSettings">保存</NButton>
      </NSpace>
    </template>
  </NModal>
</template>

<style scoped>
.app-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f4f6f9;
}
.app-header {
  padding: 14px 20px 10px;
  background: #fff;
  border-bottom: 1px solid #e8ecf0;
}
.header-inner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 8px;
}
.brand-text {
  font-size: 16px;
  font-weight: 700;
  letter-spacing: -0.01em;
  color: #1a1f2e;
}
.badge-count {
  font-size: 11px;
  font-weight: 600;
  color: #5B7FFF;
  background: #eef2ff;
  padding: 0 7px;
  border-radius: 10px;
  line-height: 18px;
}
.settings-btn {
  color: #8b95a5;
  transition: color 0.2s;
}
.settings-btn:hover {
  color: #5B7FFF;
}
.search-icon {
  color: #9aa4b2;
}
.app-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px 20px;
}
.clip-feed {
  max-width: 680px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.state-loading {
  display: flex;
  justify-content: center;
  padding-top: 100px;
}
.state-empty {
  padding-top: 100px;
}
.empty-hint {
  font-size: 13px;
  color: #9aa4b2;
  margin-top: 4px;
}
.settings-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.setting-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.setting-label {
  font-size: 13px;
  font-weight: 600;
  color: #3b4252;
}
.setting-desc {
  font-size: 12px;
  color: #9aa4b2;
  margin: 0;
}
</style>

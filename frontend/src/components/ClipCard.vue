<script setup lang="ts">
import { NCard, NIcon, NTag, useMessage } from "naive-ui"
import {
  PinOutline as PinIcon,
  Pin as PinnedIcon,
  TrashOutline,
  CopyOutline,
} from "@vicons/ionicons5"
import { copyClip, togglePin, deleteClip } from "../api"
import type { ClipItem } from "../types"

const props = defineProps<{ item: ClipItem }>()
const emit = defineEmits<{ changed: [] }>()
const message = useMessage()

function timeAgo(dateStr: string): string {
  const now = Date.now()
  const t = new Date(dateStr).getTime()
  const diff = now - t
  const mins = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  if (mins < 1) return "刚刚"
  if (mins < 60) return `${mins} 分钟前`
  if (hours < 24) return `${hours} 小时前`
  if (days < 7) return `${days} 天前`
  return new Date(dateStr).toLocaleDateString("zh-CN")
}

async function handleCopy() {
  try {
    await copyClip(props.item.id)
    message.success("已复制到剪贴板")
  } catch {
    message.error("复制失败")
  }
}

async function handlePin() {
  await togglePin(props.item.id)
  emit("changed")
}

async function handleDelete() {
  await deleteClip(props.item.id)
  emit("changed")
}
</script>

<template>
  <NCard
    :class="['clip-card', { 'clip-card--pinned': item.is_pinned }]"
    size="small"
    hoverable
    embedded
    @click="handleCopy"
  >
    <div class="card-top">
      <div class="card-tags">
        <NTag
          v-if="item.is_pinned"
          size="tiny"
          type="warning"
          :bordered="false"
          round
        >
          已置顶
        </NTag>
        <NTag
          :type="item.content_type === 'image' ? 'info' : 'default'"
          size="tiny"
          :bordered="false"
          round
        >
          {{ item.content_type === 'image' ? '图片' : '文字' }}
        </NTag>
      </div>
      <div class="card-actions" @click.stop>
        <button class="action-btn" title="置顶" @click="handlePin">
          <NIcon :component="item.is_pinned ? PinnedIcon : PinIcon" size="14" />
        </button>
        <button class="action-btn action-btn--danger" title="删除" @click="handleDelete">
          <NIcon :component="TrashOutline" size="14" />
        </button>
      </div>
    </div>

    <div class="card-body">
      <div v-if="item.content_type === 'image' && item.thumbnail_url" class="card-image-wrap">
        <img :src="item.thumbnail_url" alt="clipboard image" class="card-image" />
      </div>
      <div v-else-if="item.content_text" class="card-text">
        {{ item.content_text.length > 200 ? item.content_text.slice(0, 200) + '...' : item.content_text }}
      </div>
    </div>

    <div class="card-bottom">
      <span class="card-time">{{ timeAgo(item.created_at) }}</span>
      <button class="copy-btn" @click.stop="handleCopy">
        <NIcon :component="CopyOutline" size="12" />
        <span>复制</span>
      </button>
    </div>
  </NCard>
</template>

<style scoped>
.clip-card {
  cursor: pointer;
  transition: box-shadow 0.2s ease, transform 0.15s ease;
  border: 1px solid #e8ecf0;
  border-radius: 10px;
  overflow: hidden;
}
.clip-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  transform: translateY(-1px);
  border-color: #d0d8e4;
}
.clip-card--pinned {
  border-left: 3px solid #f0a020;
}
.card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.card-tags {
  display: flex;
  gap: 4px;
}
.card-actions {
  display: flex;
  gap: 2px;
  opacity: 0;
  transition: opacity 0.2s;
}
.clip-card:hover .card-actions {
  opacity: 1;
}
.action-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: #8b95a5;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.action-btn:hover {
  background: #f0f2f5;
  color: #3b4252;
}
.action-btn--danger:hover {
  background: #fef0ef;
  color: #e74c3c;
}
.card-body {
  min-height: 20px;
}
.card-text {
  font-size: 13px;
  line-height: 1.65;
  color: #2c3344;
  word-break: break-all;
  white-space: pre-wrap;
}
.card-image-wrap {
  display: flex;
  justify-content: center;
  padding: 4px 0;
}
.card-image {
  max-width: 100%;
  max-height: 160px;
  border-radius: 6px;
  object-fit: contain;
  background: #f8f9fb;
}
.card-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid #f0f2f5;
}
.card-time {
  font-size: 12px;
  color: #9aa4b2;
}
.copy-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border: none;
  border-radius: 6px;
  background: #f4f6f9;
  color: #5B7FFF;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.copy-btn:hover {
  background: #eef2ff;
  color: #4a6fe0;
}
</style>

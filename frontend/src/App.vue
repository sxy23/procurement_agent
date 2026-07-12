<template>
  <div class="chat-container">
    <header class="chat-header">
      <h1>
        <el-icon size="24" style="margin-right: 8px;"><ChatLineSquare /></el-icon>
        智能采购助手
      </h1>
    </header>

    <div class="messages" ref="messagesRef">
      <div
        v-for="(msg, i) in messages"
        :key="i"
        :class="['message-row', msg.role]"
      >
        <div class="avatar">
          <el-icon v-if="msg.role === 'user'" size="20"><UserFilled /></el-icon>
          <el-icon v-else size="20" color="#409eff"><Promotion /></el-icon>
        </div>
        <div class="bubble" :class="{ 'is-markdown': msg.role === 'assistant' }">
          <span v-if="msg.role === 'assistant' && !msg.content && loading" class="thinking-text">正在思考</span>
          <span v-else v-html="msg.role === 'assistant' ? renderMarkdown(msg.content) : msg.content"></span>
        </div>
      </div>
    </div>

    <div class="input-area">
      <el-input
        v-model="inputText"
        placeholder="请输入您的问题..."
        :disabled="loading"
        @keyup.enter="sendMessage"
        size="large"
      >
        <template #append>
          <el-button type="primary" :loading="loading" @click="sendMessage">
            <el-icon><Promotion /></el-icon>
            发送
          </el-button>
        </template>
      </el-input>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, nextTick, computed } from 'vue'
import { ChatLineSquare, UserFilled, Promotion } from '@element-plus/icons-vue'
import { marked } from 'marked'

function renderMarkdown(text: string): string {
  return marked(text, { breaks: true }) as string
}

const SESSION_KEY = 'procurement_session_id'

function getSessionId(): string {
  let id = localStorage.getItem(SESSION_KEY)
  if (!id) {
    id = crypto.randomUUID()
    localStorage.setItem(SESSION_KEY, id)
  }
  return id
}

const messages = ref<{ role: string; content: string }[]>([])
const inputText = ref('')
const loading = ref(false)
const messagesRef = ref<HTMLElement | null>(null)
const sessionId = getSessionId()
const token = new URLSearchParams(window.location.search).get("token") || ""

function scrollToBottom() {
  nextTick(() => {
    if (messagesRef.value) {
      messagesRef.value.scrollTop = messagesRef.value.scrollHeight
    }
  })
}

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text || loading.value) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''
  loading.value = true
  scrollToBottom()

  const idx = messages.value.push({ role: 'assistant', content: '' }) - 1

  try {
    const res = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, session_id: sessionId, token: token }),
    })

    const reader = res.body!.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          if (data === '[DONE]') break
          try {
            const parsed = JSON.parse(data)
            if (parsed.content) {
              messages.value[idx].content += parsed.content
              scrollToBottom()
            }
          } catch { /* skip */ }
        }
      }
    }
  } catch {
    messages.value[idx].content = '请求失败，请检查后端是否启动。'
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; }

.chat-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
}

.chat-header {
  background: #fff;
  padding: 16px 24px;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

.chat-header h1 {
  font-size: 20px;
  display: flex;
  align-items: center;
  color: #303133;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px 24px;
}

.message-row {
  display: flex;
  margin-bottom: 16px;
  align-items: flex-start;
}

.message-row.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-row.user .avatar {
  background: #409eff;
  color: #fff;
  margin-left: 10px;
}

.message-row.assistant .avatar {
  background: #ecf5ff;
  margin-right: 10px;
}

.bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.bubble.is-markdown {
  white-space: normal;
}

.bubble.is-markdown table {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
  font-size: 13px;
}
.bubble.is-markdown th, .bubble.is-markdown td {
  border: 1px solid #dcdcdc;
  padding: 8px 12px;
  text-align: left;
}
.bubble.is-markdown th {
  background: #f0f5ff;
  font-weight: 600;
}
.bubble.is-markdown td {
  background: #fff;
}
.bubble.is-markdown p {
  margin: 4px 0;
}
.bubble.is-markdown code {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
}

.message-row.user .bubble {
  background: #409eff;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message-row.assistant .bubble {
  background: #fff;
  color: #303133;
  border: 1px solid #e4e7ed;
  border-bottom-left-radius: 4px;
}

.bubble.thinking {
  color: #909399;
  font-style: italic;
}

.thinking-text {
  color: #909399;
  font-style: italic;
}

.thinking-text::after {
  content: '...';
  display: inline;
  animation: dot-blink 0.8s steps(3) infinite;
}

@keyframes dot-blink {
  0%   { opacity: 0.3; }
  50%  { opacity: 1; }
  100% { opacity: 0.3; }
}

.input-area {
  padding: 16px 24px 24px;
  background: #fff;
  border-top: 1px solid #e4e7ed;
}
</style>

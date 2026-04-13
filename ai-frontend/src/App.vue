<template>
  <div class="app">
    <header class="header">AI 助手（类豆包）</header>

    <div class="chat-box" ref="chatBox">
      <div v-for="(msg, idx) in messages" :key="idx" :class="['msg', msg.role]">
        <div class="bubble">{{ msg.content }}</div>
      </div>
    </div>

    <div class="input-area">
      <input
        v-model="inputText"
        @keyup.enter="sendMessage"
        placeholder="请输入问题..."
      />
      <button @click="sendMessage">发送</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'

const inputText = ref('')
const messages = ref([])
const chatBox = ref(null)

async function sendMessage() {
  const text = inputText.value.trim()
  if (!text) return

  messages.value.push({ role: 'user', content: text })
  inputText.value = ''

  await nextTick()
  chatBox.value.scrollTop = chatBox.value.scrollHeight

  const history = messages.value.slice(0, -1)

  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: text, history })
  })

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let ans = ''
  messages.value.push({ role: 'assistant', content: '' })

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    const chunk = decoder.decode(value)
    const lines = chunk.split('\n').filter(l => l.trim())

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const data = line.slice(6)
      if (data === '[DONE]') continue

      try {
        const obj = JSON.parse(data)
        const c = obj.choices?.[0]?.delta?.content || ''
        ans += c
        messages.value[messages.value.length - 1].content = ans
      } catch (e) {}
    }

    chatBox.value.scrollTop = chatBox.value.scrollHeight
  }
}

onMounted(() => {
  messages.value = [{
    role: 'assistant',
    content: '你好，我是你的 AI 助手，有什么可以帮你的？'
  }]
})
</script>

<style scoped>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
.app {
  max-width: 900px;
  margin: 0 auto;
  height: 100vh;
  display: flex;
  flex-direction: column;
  font-family: system-ui;
}
.header {
  padding: 16px;
  background: #1677ff;
  color: white;
  text-align: center;
  font-size: 18px;
}
.chat-box {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background: #f7f8fa;
}
.msg {
  display: flex;
  margin-bottom: 16px;
}
.msg.user {
  justify-content: flex-end;
}
.msg.assistant {
  justify-content: flex-start;
}
.bubble {
  max-width: 70%;
  padding: 10px 14px;
  border-radius: 14px;
  line-height: 1.5;
}
.user .bubble {
  background: #1677ff;
  color: white;
  border-bottom-right-radius: 4px;
}
.assistant .bubble {
  background: white;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
}
.input-area {
  display: flex;
  padding: 12px;
  gap: 8px;
  background: white;
  border-top: 1px solid #eee;
}
input {
  flex: 1;
  padding: 12px 16px;
  border: 1px solid #ddd;
  border-radius: 24px;
  outline: none;
  font-size: 15px;
}
button {
  padding: 0 20px;
  border: none;
  background: #1677ff;
  color: white;
  border-radius: 24px;
  cursor: pointer;
}
</style>
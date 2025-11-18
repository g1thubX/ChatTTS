<template>
  <div class="container">
    <div class="header">
      <h1>ChatTTS API Test</h1>
      <p class="subtitle">Text-to-Speech Service Testing</p>
    </div>

    <div class="status-card">
      <h2>Server Status</h2>
      <div :class="['status-indicator', apiStatus.status]">
        <span class="status-dot"></span>
        <span class="status-text">{{ apiStatus.status === 'connected' ? 'Connected' : 'Disconnected' }}</span>
      </div>
      <div v-if="apiStatus.message" class="status-message">{{ apiStatus.message }}</div>
      <button @click="checkHealth" class="btn btn-primary">Check Health</button>
    </div>

    <div class="test-section">
      <h2>Text-to-Speech Test</h2>
      
      <div class="form-group">
        <label for="text-input">Input Text</label>
        <textarea
          id="text-input"
          v-model="formData.text"
          placeholder="Enter text to convert to speech..."
          rows="4"
          class="textarea"
        ></textarea>
      </div>

      <div class="form-row">
        <div class="form-group">
          <label for="language">Language</label>
          <select v-model="formData.language" id="language" class="select">
            <option value="en">English</option>
            <option value="zh">Chinese</option>
          </select>
        </div>

        <div class="form-group">
          <label for="temperature">Temperature</label>
          <input
            v-model.number="formData.temperature"
            id="temperature"
            type="number"
            min="0"
            max="1"
            step="0.1"
            class="input"
          />
        </div>

        <div class="form-group">
          <label for="top-p">Top P</label>
          <input
            v-model.number="formData.top_p"
            id="top-p"
            type="number"
            min="0"
            max="1"
            step="0.1"
            class="input"
          />
        </div>

        <div class="form-group">
          <label for="top-k">Top K</label>
          <input
            v-model.number="formData.top_k"
            id="top-k"
            type="number"
            min="1"
            step="1"
            class="input"
          />
        </div>
      </div>

      <div class="form-group">
        <label>
          <input
            v-model="formData.skip_refine_text"
            type="checkbox"
            class="checkbox"
          />
          Skip Refine Text
        </label>
      </div>

      <button
        @click="generateSpeech"
        :disabled="loading || !formData.text.trim()"
        class="btn btn-success"
      >
        {{ loading ? 'Generating...' : 'Generate Speech' }}
      </button>

      <div v-if="error" class="error-message">
        {{ error }}
      </div>

      <div v-if="success" class="success-message">
        {{ success }}
      </div>
    </div>

    <div v-if="audioUrl" class="audio-section">
      <h2>Audio Output</h2>
      <audio :src="audioUrl" controls class="audio-player"></audio>
      <a :href="audioUrl" download="output.mp3" class="btn btn-secondary">
        Download Audio
      </a>
    </div>

    <div class="batch-test-section">
      <h2>Batch Test</h2>
      <div class="form-group">
        <label for="batch-texts">Multiple Texts (one per line)</label>
        <textarea
          id="batch-texts"
          v-model="batchTexts"
          placeholder="Line 1&#10;Line 2&#10;Line 3"
          rows="6"
          class="textarea"
        ></textarea>
      </div>

      <button
        @click="batchTest"
        :disabled="batchLoading || !batchTexts.trim()"
        class="btn btn-info"
      >
        {{ batchLoading ? 'Processing...' : 'Batch Test' }}
      </button>

      <div v-if="batchError" class="error-message">
        {{ batchError }}
      </div>

      <div v-if="batchResult" class="batch-result">
        <h3>Batch Result</h3>
        <div class="result-box">
          <p><strong>Status:</strong> {{ batchResult.status }}</p>
          <p><strong>Message:</strong> {{ batchResult.message }}</p>
          <p><strong>Count:</strong> {{ batchResult.count }}</p>
        </div>
      </div>
    </div>

    <div class="log-section">
      <h2>API Response Log</h2>
      <div class="log-box">
        <div v-for="(log, index) in logs" :key="index" class="log-entry">
          <span class="log-time">{{ formatTime(log.time) }}</span>
          <span :class="['log-method', log.method.toLowerCase()]">{{ log.method }}</span>
          <span class="log-message">{{ log.message }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatTTSTest',
  data() {
    return {
      apiStatus: {
        status: 'disconnected',
        message: ''
      },
      formData: {
        text: 'Hello, this is a test of the ChatTTS text-to-speech API.',
        language: 'en',
        skip_refine_text: false,
        temperature: 0.3,
        top_p: 0.7,
        top_k: 20
      },
      batchTexts: 'This is the first test.\nThis is the second test.\nThis is the third test.',
      loading: false,
      batchLoading: false,
      error: '',
      batchError: '',
      success: '',
      audioUrl: '',
      batchResult: null,
      logs: [],
      apiUrl: 'http://localhost:8000'
    }
  },
  mounted() {
    this.checkHealth();
    this.addLog('INFO', 'Application mounted');
  },
  methods: {
    async checkHealth() {
      try {
        this.addLog('GET', 'Checking API health...');
        const response = await fetch(`${this.apiUrl}/health`);
        const data = await response.json();
        
        if (response.ok) {
          this.apiStatus = {
            status: 'connected',
            message: `Model loaded: ${data.model_loaded}`
          };
          this.addLog('SUCCESS', `API health check passed: ${JSON.stringify(data)}`);
        } else {
          this.apiStatus = {
            status: 'error',
            message: 'API returned an error'
          };
          this.addLog('ERROR', `Health check failed: ${data.detail || 'Unknown error'}`);
        }
      } catch (err) {
        this.apiStatus = {
          status: 'disconnected',
          message: `Connection failed: ${err.message}`
        };
        this.addLog('ERROR', `Connection error: ${err.message}`);
      }
    },

    async generateSpeech() {
      if (!this.formData.text.trim()) {
        this.error = 'Please enter some text';
        return;
      }

      this.loading = true;
      this.error = '';
      this.success = '';
      this.audioUrl = '';

      try {
        this.addLog('POST', `Sending TTS request with text: "${this.formData.text.substring(0, 50)}..."`);

        const response = await fetch(`${this.apiUrl}/tts`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(this.formData)
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }

        const blob = await response.blob();
        this.audioUrl = URL.createObjectURL(blob);
        this.success = 'Audio generated successfully!';
        this.addLog('SUCCESS', 'Audio generated successfully');
      } catch (err) {
        this.error = `Error: ${err.message}`;
        this.addLog('ERROR', `TTS generation failed: ${err.message}`);
      } finally {
        this.loading = false;
      }
    },

    async batchTest() {
      const texts = this.batchTexts
        .split('\n')
        .map(t => t.trim())
        .filter(t => t.length > 0);

      if (texts.length === 0) {
        this.batchError = 'Please enter at least one text';
        return;
      }

      this.batchLoading = true;
      this.batchError = '';
      this.batchResult = null;

      try {
        this.addLog('POST', `Sending batch TTS request with ${texts.length} texts`);

        const response = await fetch(`${this.apiUrl}/tts-batch`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify(texts)
        });

        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        this.batchResult = data;
        this.addLog('SUCCESS', `Batch test passed: ${data.message}`);
      } catch (err) {
        this.batchError = `Error: ${err.message}`;
        this.addLog('ERROR', `Batch test failed: ${err.message}`);
      } finally {
        this.batchLoading = false;
      }
    },

    addLog(method, message) {
      this.logs.unshift({
        time: new Date(),
        method: method,
        message: message
      });
      if (this.logs.length > 50) {
        this.logs.pop();
      }
    },

    formatTime(date) {
      return date.toLocaleTimeString();
    }
  }
}
</script>

<style scoped>
:root {
  --primary-color: #3b82f6;
  --success-color: #10b981;
  --error-color: #ef4444;
  --warning-color: #f59e0b;
  --info-color: #06b6d4;
  --border-color: #e5e7eb;
  --bg-light: #f9fafb;
  --bg-dark: #111827;
  --text-dark: #1f2937;
  --text-light: #6b7280;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen', 'Ubuntu', 'Cantarell', sans-serif;
  background-color: var(--bg-light);
  min-height: 100vh;
}

.header {
  text-align: center;
  margin-bottom: 40px;
  padding-bottom: 20px;
  border-bottom: 2px solid var(--border-color);
}

.header h1 {
  font-size: 2.5rem;
  color: var(--text-dark);
  margin-bottom: 10px;
}

.subtitle {
  font-size: 1.1rem;
  color: var(--text-light);
}

.status-card,
.test-section,
.batch-test-section,
.audio-section,
.log-section {
  background: white;
  border-radius: 8px;
  padding: 25px;
  margin-bottom: 25px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  border: 1px solid var(--border-color);
}

h2 {
  font-size: 1.5rem;
  color: var(--text-dark);
  margin-bottom: 20px;
  border-bottom: 2px solid var(--primary-color);
  padding-bottom: 10px;
}

h3 {
  font-size: 1.2rem;
  color: var(--text-dark);
  margin-bottom: 15px;
}

.status-indicator {
  display: flex;
  align-items: center;
  padding: 15px;
  border-radius: 6px;
  margin-bottom: 15px;
  font-weight: 600;
}

.status-indicator.connected {
  background-color: #d1fae5;
  color: #065f46;
}

.status-indicator.disconnected {
  background-color: #fee2e2;
  color: #7f1d1d;
}

.status-indicator.error {
  background-color: #fee2e2;
  color: #7f1d1d;
}

.status-dot {
  display: inline-block;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-right: 10px;
}

.status-indicator.connected .status-dot {
  background-color: #10b981;
  animation: pulse 2s infinite;
}

.status-indicator.disconnected .status-dot,
.status-indicator.error .status-dot {
  background-color: #ef4444;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.status-message {
  padding: 10px 0;
  color: var(--text-light);
  font-size: 0.95rem;
}

.form-group {
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

label {
  display: block;
  font-weight: 600;
  color: var(--text-dark);
  margin-bottom: 8px;
  font-size: 0.95rem;
}

.textarea,
.input,
.select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-family: inherit;
  font-size: 0.95rem;
  transition: all 0.3s ease;
}

.textarea:focus,
.input:focus,
.select:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.textarea {
  resize: vertical;
  min-height: 100px;
}

.checkbox {
  margin-right: 8px;
  cursor: pointer;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-block;
  text-align: center;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background-color: var(--primary-color);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #2563eb;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.btn-success {
  background-color: var(--success-color);
  color: white;
}

.btn-success:hover:not(:disabled) {
  background-color: #059669;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
}

.btn-info {
  background-color: var(--info-color);
  color: white;
}

.btn-info:hover:not(:disabled) {
  background-color: #0891b2;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(6, 182, 212, 0.4);
}

.btn-secondary {
  background-color: #6b7280;
  color: white;
  margin-top: 10px;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #4b5563;
}

.error-message {
  background-color: #fee2e2;
  color: #991b1b;
  padding: 12px 16px;
  border-radius: 6px;
  margin-top: 15px;
  border-left: 4px solid var(--error-color);
}

.success-message {
  background-color: #d1fae5;
  color: #065f46;
  padding: 12px 16px;
  border-radius: 6px;
  margin-top: 15px;
  border-left: 4px solid var(--success-color);
}

.audio-player {
  width: 100%;
  margin-bottom: 15px;
  height: 50px;
}

.batch-result {
  background-color: var(--bg-light);
  padding: 15px;
  border-radius: 6px;
  margin-top: 15px;
}

.result-box {
  background: white;
  padding: 15px;
  border-radius: 6px;
  border-left: 4px solid var(--success-color);
}

.result-box p {
  margin: 10px 0;
  color: var(--text-dark);
}

.log-box {
  background-color: var(--bg-dark);
  color: #10b981;
  padding: 15px;
  border-radius: 6px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 0.85rem;
  max-height: 400px;
  overflow-y: auto;
}

.log-entry {
  display: flex;
  align-items: center;
  padding: 5px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.log-entry:last-child {
  border-bottom: none;
}

.log-time {
  color: #6366f1;
  min-width: 100px;
  margin-right: 10px;
}

.log-method {
  font-weight: bold;
  min-width: 60px;
  margin-right: 10px;
  padding: 2px 6px;
  border-radius: 3px;
  text-transform: uppercase;
  font-size: 0.75rem;
}

.log-method.get {
  background-color: #3b82f6;
}

.log-method.post {
  background-color: #10b981;
}

.log-method.success {
  background-color: #f59e0b;
}

.log-method.error {
  background-color: #ef4444;
}

.log-method.info {
  background-color: #06b6d4;
}

.log-message {
  flex: 1;
  color: #d1d5db;
  word-break: break-word;
}

@media (max-width: 768px) {
  .container {
    padding: 15px;
  }

  .header h1 {
    font-size: 1.8rem;
  }

  .form-row {
    grid-template-columns: 1fr;
  }

  .btn {
    width: 100%;
  }
}
</style>

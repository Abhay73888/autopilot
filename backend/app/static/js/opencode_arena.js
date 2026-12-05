/**
 * opencode_arena.js — Live OpenCode Arena Control Center inside AUTOPILOT Studio OS
 *
 * Connects via AUTOPILOT's authenticated backend proxy (/api/v1/opencode/*)
 * so OpenCode & Arena credentials stay strictly on the server.
 */

(function () {
  const ocState = {
    initialized: false,
    status: null,
    models: [],
    agents: [],
    defaultModel: 'arena/coding-router-preview',
    sessions: [],
    activeSessionId: null,
    activeSessionObj: null,
    messages: [],
    logs: [],
    executionStatus: 'idle', // idle | connecting | streaming | busy | aborted | error
    abortController: null,
  };

  function _ocHeaders(extra = {}) {
    const headers = { 'Content-Type': 'application/json', ...extra };
    if (typeof state !== 'undefined' && state) {
      if (state.token) headers['Authorization'] = 'Bearer ' + state.token;
      if (state.workspaceId && state.user && (state.workspaceId === state.user.currentWorkspaceId || state.workspaceId === ('ws_' + state.user.id))) {
        headers['X-Workspace-Id'] = state.workspaceId;
      }
    }
    return headers;
  }

  async function _ocFetch(url, options = {}) {
    const res = await fetch(url, { ...options, headers: _ocHeaders(options.headers || {}) });
    if (res.status === 401 && typeof toggleAuthModal === 'function') {
      if (typeof clearSession === 'function') clearSession();
      toggleAuthModal();
    }
    return res;
  }

  function _esc(str) {
    return String(str == null ? '' : str).replace(/[&<>"']/g, function (s) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[s];
    });
  }

  function _formatMd(raw) {
    let text = _esc(raw || '');
    text = text.replace(/```(\w*)\n?([\s\S]*?)```/g, function (_, lang, code) {
      return `<pre><code>${code.trim()}</code></pre>`;
    });
    text = text.replace(/`([^`]+)`/g, '<code>$1</code>');
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    text = text.replace(/^\s*[-*]\s+(.*)$/gm, '<li style="margin-left:18px;">$1</li>');
    text = text.replace(/\n/g, '<br>');
    return text;
  }

  function _fmtTime(ts) {
    if (!ts) return '--';
    try {
      const d = typeof ts === 'number' ? new Date(ts) : new Date(ts);
      return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    } catch {
      return '--';
    }
  }

  function _updateSidebarBadge(connected) {
    const badge = document.getElementById('sidebarOpencodeBadge');
    if (!badge) return;
    if (connected) {
      badge.innerText = 'LIVE';
      badge.style.background = 'rgba(16, 185, 129, 0.25)';
      badge.style.color = '#6EE7B7';
    } else {
      badge.innerText = 'ARENA';
      badge.style.background = 'rgba(139, 92, 246, 0.25)';
      badge.style.color = '#C4B5FD';
    }
  }

  function _setExecutionStatus(nextStatus, detailText) {
    ocState.executionStatus = nextStatus;
    const pill = document.getElementById('ocExecStatusPill');
    const stopBtn = document.getElementById('btnOpencodeStop');
    const sendBtn = document.getElementById('btnOpencodeSend');
    const isActive = nextStatus === 'connecting' || nextStatus === 'streaming' || nextStatus === 'busy';

    if (pill) {
      const labels = {
        idle: 'IDLE',
        connecting: 'CONNECTING...',
        streaming: 'STREAMING LIVE',
        busy: 'AGENT BUSY',
        aborted: 'ABORTED',
        error: 'ERROR',
      };
      const colors = {
        idle: 'rgba(148, 163, 184, 0.15); color: #94A3B8; border-color: rgba(148, 163, 184, 0.3)',
        connecting: 'rgba(245, 158, 11, 0.15); color: #FBBF24; border-color: rgba(245, 158, 11, 0.4)',
        streaming: 'rgba(6, 182, 212, 0.18); color: #22D3EE; border-color: rgba(6, 182, 212, 0.45)',
        busy: 'rgba(139, 92, 246, 0.2); color: #C4B5FD; border-color: rgba(139, 92, 246, 0.45)',
        aborted: 'rgba(245, 158, 11, 0.2); color: #FCD34D; border-color: rgba(245, 158, 11, 0.4)',
        error: 'rgba(239, 68, 68, 0.2); color: #FDA4AF; border-color: rgba(239, 68, 68, 0.45)',
      };
      pill.style.cssText = `padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; font-family: var(--font-mono); border: 1px solid; background: ${colors[nextStatus] || colors.idle}`;
      pill.innerText = detailText || labels[nextStatus] || nextStatus.toUpperCase();
    }

    if (stopBtn) {
      stopBtn.disabled = !isActive;
      stopBtn.style.opacity = isActive ? '1' : '0.45';
    }
    if (sendBtn) {
      sendBtn.disabled = isActive;
      sendBtn.style.opacity = isActive ? '0.6' : '1';
    }
  }

  function _renderStatusBanner(st) {
    const connPill = document.getElementById('ocConnectionPill');
    const serverMeta = document.getElementById('ocServerMetaText');
    const integBadge = document.getElementById('integOpencodeBadge');
    const integDesc = document.getElementById('integOpencodeMeta');

    _updateSidebarBadge(Boolean(st && st.connected));

    if (!st) return;

    if (connPill) {
      if (st.connected) {
        connPill.className = 'badge badge-success';
        connPill.innerText = `● Connected v${st.version || '1.19+'}`;
      } else if (!st.configured) {
        connPill.className = 'badge badge-purple';
        connPill.innerText = '○ Production Env Required';
      } else {
        connPill.className = 'badge badge-danger';
        connPill.innerText = '○ Disconnected';
      }
    }

    if (serverMeta) {
      const parts = [];
      if (st.serverDisplay) parts.push(`Server: ${st.serverDisplay}`);
      parts.push(`Mode: ${st.mode || 'local'}`);
      if (st.arenaConnected) parts.push('Arena Provider: Connected');
      if (st.opencodeConnected) parts.push('OpenCode Catalog: Ready');
      if (st.authMode && st.authMode !== 'none') parts.push(`Auth: ${st.authMode}`);
      serverMeta.innerText = parts.join(' • ');
    }

    if (integBadge) {
      integBadge.className = st.connected ? 'badge badge-success' : 'badge badge-danger';
      integBadge.innerText = st.connected ? `Connected v${st.version || '1.19+'}` : 'Offline / Unconfigured';
    }
    if (integDesc) {
      integDesc.innerText = st.connected
        ? `${st.serverDisplay || 'OpenCode'} • Default: ${st.defaultModel || 'arena/coding-router-preview'}`
        : (st.lastError || 'Connect an OpenCode server via OPENCODE_BASE_URL');
    }

    const alertBox = document.getElementById('ocConnectionAlert');
    if (alertBox) {
      if (st.lastError) {
        alertBox.style.display = 'block';
        alertBox.innerText = st.lastError;
      } else {
        alertBox.style.display = 'none';
      }
    }
  }

  function _renderModelsAndAgents() {
    const modelSelect = document.getElementById('opencodeModelSelect');
    const agentSelect = document.getElementById('opencodeAgentSelect');

    if (modelSelect) {
      const prevVal = modelSelect.value;
      if (!ocState.models.length) {
        modelSelect.innerHTML = `<option value="${_esc(ocState.defaultModel)}">${_esc(ocState.defaultModel)}</option>`;
      } else {
        modelSelect.innerHTML = ocState.models.map(m => {
          const tag = m.isArena ? '★ Arena' : m.providerName;
          return `<option value="${_esc(m.id)}">${_esc(m.name)} (${_esc(tag)}) — ${_esc(m.id)}</option>`;
        }).join('');
        if (prevVal && ocState.models.some(m => m.id === prevVal)) {
          modelSelect.value = prevVal;
        } else if (ocState.defaultModel && ocState.models.some(m => m.id === ocState.defaultModel)) {
          modelSelect.value = ocState.defaultModel;
        }
      }
    }

    if (agentSelect) {
      const prevAg = agentSelect.value;
      if (!ocState.agents.length) {
        agentSelect.innerHTML = '<option value="build">build (default)</option>';
      } else {
        agentSelect.innerHTML = ocState.agents.map(a =>
          `<option value="${_esc(a.name)}">${_esc(a.name)} (${_esc(a.mode || 'primary')})</option>`
        ).join('');
        if (prevAg && ocState.agents.some(a => a.name === prevAg)) {
          agentSelect.value = prevAg;
        }
      }
    }
  }

  function _renderSessions() {
    const listEl = document.getElementById('opencodeSessionsList');
    if (!listEl) return;

    if (!ocState.sessions.length) {
      listEl.innerHTML = '<div style="padding:18px; text-align:center; color:var(--text-muted); font-size:12.5px;">No OpenCode sessions yet. Click <strong>+ New</strong> to start.</div>';
      return;
    }

    listEl.innerHTML = ocState.sessions.map(s => {
      const active = s.id === ocState.activeSessionId;
      const busy = s.status === 'busy' || s.status === 'streaming';
      return `
        <div onclick="selectOpenCodeSession('${_esc(s.id)}')"
             style="padding:10px 12px; border-radius:8px; cursor:pointer; margin-bottom:6px; border:1px solid ${active ? 'rgba(6,182,212,0.6)' : 'var(--surface-border)'}; background:${active ? 'rgba(6,182,212,0.12)' : 'rgba(255,255,255,0.02)'}; transition: all 0.15s;">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
            <div style="font-size:12.5px; font-weight:600; color:#F8FAFC; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
              ${busy ? '<span style="color:#22D3EE;">● </span>' : ''}${_esc(s.title || s.id)}
            </div>
            <span style="font-size:10px; font-family:var(--font-mono); color:${busy ? '#22D3EE' : 'var(--text-subtle)'};">${_esc(s.status || 'idle')}</span>
          </div>
          <div style="display:flex; justify-content:space-between; margin-top:4px; font-size:10.5px; color:var(--text-muted); font-family:var(--font-mono);">
            <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap; max-width:155px;">${_esc(s.model || s.agent || 'arena')}</span>
            <span>${_esc(_fmtTime(s.updated))}</span>
          </div>
        </div>
      `;
    }).join('');
  }

  function _renderActiveSessionHeader() {
    const titleEl = document.getElementById('ocActiveSessionTitle');
    const subEl = document.getElementById('ocActiveSessionSub');
    if (!ocState.activeSessionId) {
      if (titleEl) titleEl.innerText = 'Select or Start an OpenCode Session';
      if (subEl) subEl.innerText = 'No session selected — sending a prompt will create a session automatically';
      return;
    }
    const ses = ocState.activeSessionObj || ocState.sessions.find(s => s.id === ocState.activeSessionId);
    if (titleEl) titleEl.innerText = (ses && ses.title) ? ses.title : ocState.activeSessionId;
    if (subEl) {
      const bits = [ocState.activeSessionId];
      if (ses && ses.directory) bits.push(ses.directory);
      if (ses && ses.version) bits.push(`v${ses.version}`);
      subEl.innerText = bits.join(' • ');
    }
  }

  function _renderChat() {
    const feed = document.getElementById('opencodeChatFeed');
    if (!feed) return;

    if (!ocState.messages.length) {
      feed.innerHTML = `
        <div class="copilot-msg bot">
          <div class="copilot-avatar">⚔️</div>
          <div class="copilot-bubble">
            <strong>OpenCode Arena Connected</strong><br><br>
            Select a model (like <code>arena/coding-router-preview</code>) above and submit a prompt below. Real-time streaming deltas, tool executions, reasoning traces, and abort controls are connected directly to your OpenCode instance.
          </div>
        </div>
      `;
      return;
    }

    feed.innerHTML = ocState.messages.map(m => {
      const isUser = m.role === 'user';
      const toolsHtml = (m.tools && m.tools.length)
        ? `<div style="display:flex; flex-wrap:wrap; gap:6px; margin-bottom:8px;">${m.tools.map(t =>
            `<span style="font-size:10.5px; font-family:var(--font-mono); padding:2px 8px; border-radius:6px; background:rgba(139,92,246,0.16); border:1px solid rgba(139,92,246,0.35); color:#DDD6FE;">🔧 ${_esc(t.tool)} (${_esc(t.status)})</span>`
          ).join('')}</div>`
        : '';

      const reasonHtml = m.reasoning
        ? `<details style="margin-bottom:8px; font-size:11.5px; color:var(--text-muted); background:rgba(0,0,0,0.25); padding:6px 10px; border-radius:6px; border:1px solid var(--surface-border);">
             <summary style="cursor:pointer; font-weight:600;">💭 Reasoning Trace</summary>
             <div style="margin-top:6px; white-space:pre-wrap;">${_esc(m.reasoning)}</div>
           </details>`
        : '';

      const errHtml = m.error
        ? `<div style="margin-top:6px; padding:8px 10px; border-radius:6px; background:rgba(239,68,68,0.14); border:1px solid rgba(239,68,68,0.4); color:#FDA4AF; font-size:12px; font-family:var(--font-mono);">
             ⚠️ ${m.error.statusCode ? 'HTTP ' + _esc(m.error.statusCode) + ': ' : ''}${_esc(m.error.message)}
           </div>`
        : '';

      const metaTag = !isUser && (m.providerID || m.modelID)
        ? `<div style="margin-top:6px; font-size:10px; color:var(--text-subtle); font-family:var(--font-mono);">${_esc(m.providerID || '')}/${_esc(m.modelID || '')}${m.tokens && m.tokens.total ? ' • ' + m.tokens.total + ' tok' : ''}</div>`
        : '';

      const bodyHtml = m.text ? _formatMd(m.text) : (m.streaming ? '<em style="color:var(--accent-cyan);">Streaming response...</em>' : (!m.error ? '<em style="color:var(--text-muted);">(No text output)</em>' : ''));

      return `
        <div class="copilot-msg ${isUser ? 'user' : 'bot'}" style="max-width:92%;">
          <div class="copilot-avatar">${isUser ? 'U' : '⚔️'}</div>
          <div class="copilot-bubble">
            ${toolsHtml}
            ${reasonHtml}
            <div>${bodyHtml}</div>
            ${errHtml}
            ${metaTag}
          </div>
        </div>
      `;
    }).join('');

    feed.scrollTop = feed.scrollHeight;
  }

  function _renderLogs() {
    const el = document.getElementById('opencodeErrorLogsList');
    if (!el) return;
    if (!ocState.logs.length) {
      el.innerHTML = '<div style="padding:12px; text-align:center; color:var(--text-subtle); font-size:11.5px;">No OpenCode error events logged.</div>';
      return;
    }
    el.innerHTML = ocState.logs.map(lg => {
      const color = lg.level === 'error' || lg.level === 'critical' ? '#FDA4AF' : (lg.level === 'warning' ? '#FCD34D' : '#93C5FD');
      return `
        <div style="padding:8px 10px; border-bottom:1px solid rgba(255,255,255,0.05); font-size:11px; font-family:var(--font-mono);">
          <div style="display:flex; justify-content:space-between; color:var(--text-subtle); margin-bottom:3px;">
            <span style="color:${color}; font-weight:700;">[${_esc((lg.level || 'info').toUpperCase())}] ${_esc(lg.source || 'opencode')}${lg.statusCode ? ' (' + lg.statusCode + ')' : ''}</span>
            <span>${_esc(_fmtTime(lg.timestamp))}</span>
          </div>
          <div style="color:var(--text-main); word-break:break-word;">${_esc(lg.message)}</div>
        </div>
      `;
    }).join('');
  }

  async function refreshOpenCodeStatus(silent = false) {
    try {
      const res = await _ocFetch('/api/v1/opencode/status');
      const d = await res.json();
      if (d && d.success && d.data) {
        ocState.status = d.data;
        if (d.data.defaultModel) ocState.defaultModel = d.data.defaultModel;
        _renderStatusBanner(d.data);
        return d.data;
      }
    } catch (err) {
      if (!silent) console.warn('OpenCode status check failed:', err);
    }
    return null;
  }

  async function loadOpenCodeModels() {
    try {
      const res = await _ocFetch('/api/v1/opencode/models');
      const d = await res.json();
      if (d && d.success && d.data) {
        ocState.models = d.data.models || [];
        ocState.agents = d.data.agents || [];
        if (d.data.defaultModel) ocState.defaultModel = d.data.defaultModel;
        _renderModelsAndAgents();
      }
    } catch (err) {
      console.warn('OpenCode models load failed:', err);
    }
  }

  async function loadOpenCodeSessions(autoSelectFirst = true) {
    try {
      const res = await _ocFetch('/api/v1/opencode/sessions');
      const d = await res.json();
      if (d && d.success && d.data) {
        ocState.sessions = d.data.sessions || [];
        _renderSessions();
        if (autoSelectFirst && !ocState.activeSessionId && ocState.sessions.length > 0) {
          await selectOpenCodeSession(ocState.sessions[0].id);
        } else {
          _renderActiveSessionHeader();
        }
      }
    } catch (err) {
      console.warn('OpenCode sessions load failed:', err);
    }
  }

  async function selectOpenCodeSession(sessionId) {
    ocState.activeSessionId = sessionId;
    _renderSessions();
    _renderActiveSessionHeader();
    try {
      const res = await _ocFetch(`/api/v1/opencode/sessions/${encodeURIComponent(sessionId)}`);
      const d = await res.json();
      if (d && d.success && d.data) {
        ocState.activeSessionObj = d.data.session;
        ocState.messages = d.data.messages || [];
        _renderActiveSessionHeader();
        _renderChat();
        const st = d.data.status || 'idle';
        if (ocState.executionStatus !== 'streaming') {
          _setExecutionStatus(st === 'busy' ? 'busy' : 'idle');
        }
      }
    } catch (err) {
      if (typeof showToast === 'function') showToast('Failed to load session: ' + err.message);
    }
  }

  async function createOpenCodeSession(customTitle) {
    const titleInput = document.getElementById('ocNewSessionTitle');
    const title = (customTitle || (titleInput ? titleInput.value : '') || '').trim() || undefined;
    const modelSel = document.getElementById('opencodeModelSelect');
    const agentSel = document.getElementById('opencodeAgentSelect');
    const modelVal = modelSel ? modelSel.value : '';
    let providerID = null, modelID = null;
    if (modelVal && modelVal.includes('/')) {
      const parts = modelVal.split('/');
      providerID = parts[0];
      modelID = parts.slice(1).join('/');
    }
    try {
      const res = await _ocFetch('/api/v1/opencode/sessions', {
        method: 'POST',
        body: JSON.stringify({
          title,
          agent: agentSel ? agentSel.value : 'build',
          providerID,
          modelID,
        }),
      });
      const d = await res.json();
      if (d && d.success && d.data && d.data.id) {
        if (titleInput) titleInput.value = '';
        await loadOpenCodeSessions(false);
        await selectOpenCodeSession(d.data.id);
        if (typeof showToast === 'function') showToast('✓ New OpenCode Arena session created');
        return d.data.id;
      } else {
        const msg = (d && (d.detail || (d.error && d.error.message))) || 'Failed to create session';
        if (typeof showToast === 'function') showToast('⚠️ ' + msg);
      }
    } catch (err) {
      if (typeof showToast === 'function') showToast('⚠️ ' + err.message);
    }
    return null;
  }

  async function sendOpenCodePrompt() {
    const input = document.getElementById('opencodePromptInput');
    if (!input) return;
    const promptText = input.value.trim();
    if (!promptText) return;
    if (ocState.executionStatus === 'streaming' || ocState.executionStatus === 'connecting') {
      return;
    }

    if (!ocState.activeSessionId) {
      const createdId = await createOpenCodeSession(promptText.slice(0, 48));
      if (!createdId) return;
    }

    const sid = ocState.activeSessionId;
    const modelSel = document.getElementById('opencodeModelSelect');
    const agentSel = document.getElementById('opencodeAgentSelect');
    const modelVal = modelSel ? modelSel.value : '';
    let providerID = null, modelID = null;
    if (modelVal && modelVal.includes('/')) {
      const parts = modelVal.split('/');
      providerID = parts[0];
      modelID = parts.slice(1).join('/');
    }

    input.value = '';

    // Append optimistic user + streaming assistant placeholder
    ocState.messages.push({ id: 'local_user_' + Date.now(), role: 'user', text: promptText, tools: [] });
    const assistantMsg = {
      id: 'local_asst_' + Date.now(),
      role: 'assistant',
      providerID,
      modelID,
      text: '',
      reasoning: '',
      tools: [],
      error: null,
      streaming: true,
    };
    ocState.messages.push(assistantMsg);
    _renderChat();
    _setExecutionStatus('connecting');

    const ctrl = new AbortController();
    ocState.abortController = ctrl;

    try {
      const res = await fetch(`/api/v1/opencode/sessions/${encodeURIComponent(sid)}/stream`, {
        method: 'POST',
        headers: _ocHeaders(),
        body: JSON.stringify({
          prompt: promptText,
          providerID,
          modelID,
          agent: agentSel ? agentSel.value : 'build',
        }),
        signal: ctrl.signal,
      });

      if (res.status === 401) {
        if (typeof clearSession === 'function') clearSession();
        if (typeof toggleAuthModal === 'function') toggleAuthModal();
        _setExecutionStatus('error');
        return;
      }

      if (!res.ok || !res.body) {
        let errTxt = `HTTP ${res.status}`;
        try {
          const errJson = await res.json();
          errTxt = (errJson && (errJson.detail || (errJson.error && errJson.error.message))) || errTxt;
        } catch {}
        assistantMsg.streaming = false;
        assistantMsg.error = { statusCode: res.status, message: errTxt };
        _renderChat();
        _setExecutionStatus('error');
        await loadOpenCodeLogs();
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buf = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += decoder.decode(value, { stream: true });

        const lines = buf.split('\n');
        buf = lines.pop() || '';

        for (const rawLine of lines) {
          const line = rawLine.trim();
          if (!line || !line.startsWith('data:')) continue;
          let ev = null;
          try {
            ev = JSON.parse(line.slice(5).trim());
          } catch {
            continue;
          }

          if (ev.type === 'status') {
            if (ev.status === 'streaming' || ev.status === 'busy') _setExecutionStatus('streaming');
            else if (ev.status === 'idle') _setExecutionStatus('idle');
          } else if (ev.type === 'delta') {
            _setExecutionStatus('streaming');
            if (ev.field === 'reasoning') {
              assistantMsg.reasoning += (ev.delta || '');
            } else {
              assistantMsg.text += (ev.delta || '');
            }
            _renderChat();
          } else if (ev.type === 'tool') {
            const idx = assistantMsg.tools.findIndex(t => t.tool === ev.tool && t.title === ev.title);
            if (idx >= 0) assistantMsg.tools[idx].status = ev.status;
            else assistantMsg.tools.push({ tool: ev.tool, status: ev.status, title: ev.title });
            _renderChat();
          } else if (ev.type === 'step_finish') {
            if (ev.tokens) assistantMsg.tokens = ev.tokens;
          } else if (ev.type === 'error') {
            assistantMsg.streaming = false;
            assistantMsg.error = ev.error || { message: ev.message || 'OpenCode error' };
            _renderChat();
            _setExecutionStatus('error');
          } else if (ev.type === 'done') {
            assistantMsg.streaming = false;
            _setExecutionStatus(ev.hasError ? 'error' : 'idle');
          }
        }
      }

      assistantMsg.streaming = false;
      if (ocState.executionStatus === 'streaming' || ocState.executionStatus === 'connecting') {
        _setExecutionStatus('idle');
      }
      await selectOpenCodeSession(sid);
      await loadOpenCodeLogs();
      await loadOpenCodeSessions(false);
    } catch (err) {
      assistantMsg.streaming = false;
      if (err && err.name === 'AbortError') {
        _setExecutionStatus('aborted');
        assistantMsg.text += '\n\n_[Execution stopped by user]_';
      } else {
        assistantMsg.error = { message: err ? err.message : 'Stream failure' };
        _setExecutionStatus('error');
      }
      _renderChat();
      await loadOpenCodeLogs();
    } finally {
      ocState.abortController = null;
    }
  }

  async function stopOpenCodeExecution() {
    if (ocState.abortController) {
      try { ocState.abortController.abort(); } catch {}
    }
    if (ocState.activeSessionId) {
      try {
        await _ocFetch(`/api/v1/opencode/sessions/${encodeURIComponent(ocState.activeSessionId)}/abort`, {
          method: 'POST',
        });
      } catch (err) {
        console.warn('Abort call warning:', err);
      }
    }
    _setExecutionStatus('aborted');
    await loadOpenCodeLogs();
    await loadOpenCodeSessions(false);
  }

  async function loadOpenCodeLogs() {
    try {
      const res = await _ocFetch('/api/v1/opencode/logs?limit=50');
      const d = await res.json();
      if (d && d.success && d.data) {
        ocState.logs = d.data.logs || [];
        _renderLogs();
      }
    } catch (err) {
      console.warn('Load OpenCode logs warning:', err);
    }
  }

  async function clearOpenCodeLogs() {
    try {
      await _ocFetch('/api/v1/opencode/logs', { method: 'DELETE' });
      ocState.logs = [];
      _renderLogs();
      if (typeof showToast === 'function') showToast('✓ OpenCode error logs cleared');
    } catch {}
  }

  async function initOpenCodeArena() {
    _setExecutionStatus(ocState.executionStatus || 'idle');
    const st = await refreshOpenCodeStatus();
    if (st && st.connected) {
      await Promise.all([
        loadOpenCodeModels(),
        loadOpenCodeSessions(!ocState.activeSessionId),
        loadOpenCodeLogs(),
      ]);
    } else {
      await loadOpenCodeLogs();
    }
    ocState.initialized = true;
  }

  window.initOpenCodeArena = initOpenCodeArena;
  window.refreshOpenCodeStatus = refreshOpenCodeStatus;
  window.loadOpenCodeModels = loadOpenCodeModels;
  window.loadOpenCodeSessions = loadOpenCodeSessions;
  window.selectOpenCodeSession = selectOpenCodeSession;
  window.createOpenCodeSession = createOpenCodeSession;
  window.sendOpenCodePrompt = sendOpenCodePrompt;
  window.stopOpenCodeExecution = stopOpenCodeExecution;
  window.loadOpenCodeLogs = loadOpenCodeLogs;
  window.clearOpenCodeLogs = clearOpenCodeLogs;
})();

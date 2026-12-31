(function () {
      const usData = __US_DATA_JSON__;
      let usSort = 'chg';
      let selectedSym = 'MU';
      const usChart = document.getElementById('usTechChart');
      const usNote = document.getElementById('usTechNote');

      function renderUsChart() {
        const sorted = [...usData].sort((a, b) => usSort === 'chg' ? a.chg - b.chg : b.price - a.price);
        const maxAbs = Math.max(...sorted.map((d) => Math.abs(d.chg)));
        usChart.innerHTML = sorted.map((d) => {
          const w = Math.max(4, Math.round((Math.abs(d.chg) / maxAbs) * 100));
          const sel = d.sym === selectedSym ? ' selected' : '';
          return '<div class="bar-row num' + sel + '" data-sym="' + d.sym + '">' +
            '<span><strong>' + d.name + '</strong> <span class="mono muted" style="font-size:11px;">' + d.sym + '</span></span>' +
            '<span class="mono" style="text-align:right;font-size:12px;">$' + d.price.toFixed(2) + '</span>' +
            '<div class="bar-track"><div class="bar-fill" style="width:' + w + '%;"></div></div>' +
            '<span class="down" style="text-align:right;font-weight:700;font-size:12px;">' + d.chg.toFixed(2) + '%</span>' +
          '</div>';
        }).join('');
        usChart.querySelectorAll('.bar-row').forEach((row) => {
          row.addEventListener('click', () => {
            selectedSym = row.dataset.sym;
            const item = usData.find((x) => x.sym === selectedSym);
            usNote.innerHTML = '<strong>' + item.name + ' (' + item.sym + ') · $' + item.price.toFixed(2) + ' (' + item.chg.toFixed(2) + '%)：</strong>' + item.note;
            renderUsChart();
          });
        });
      }
      renderUsChart();

      document.querySelectorAll('#usSortBtns .pill-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#usSortBtns .pill-btn').forEach((b) => b.classList.toggle('active', b === btn));
          usSort = btn.dataset.sort;
          renderUsChart();
        });
      });

      const sections = document.querySelectorAll('.brief-section');
      document.querySelectorAll('#sectionNav .nav-tab').forEach((tab) => {
        tab.addEventListener('click', () => {
          document.querySelectorAll('#sectionNav .nav-tab').forEach((t) => t.classList.toggle('active', t === tab));
          const f = tab.dataset.filter;
          sections.forEach((sec) => sec.classList.toggle('hidden', f !== 'all' && sec.dataset.section !== f));
        });
      });

      const hkCards = document.querySelectorAll('.hk-card');
      const hkCardsView = document.getElementById('hkCardsView');
      const hkTableView = document.getElementById('hkTableView');
      const hkViewToggle = document.getElementById('hkViewToggle');
      let hkTableMode = false;
      document.querySelectorAll('#hkFilterBtns .pill-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#hkFilterBtns .pill-btn').forEach((b) => b.classList.toggle('active', b === btn));
          const code = btn.dataset.hk;
          if (hkTableMode) { hkTableMode = false; hkCardsView.classList.remove('hidden'); hkTableView.classList.add('hidden'); hkViewToggle.textContent = '切换：横向对比表格'; }
          hkCards.forEach((c) => c.classList.toggle('hidden', code !== 'all' && c.dataset.hkCard !== code));
        });
      });
      hkViewToggle.addEventListener('click', () => {
        hkTableMode = !hkTableMode;
        hkCardsView.classList.toggle('hidden', hkTableMode);
        hkTableView.classList.toggle('hidden', !hkTableMode);
        hkViewToggle.textContent = hkTableMode ? '切换：研报卡片视图' : '切换：横向对比表格';
      });

      const aiGrid = document.getElementById('aiGrid');
      const aiCols = document.querySelectorAll('[data-ai-col]');
      document.querySelectorAll('#aiRegionBtns .pill-btn').forEach((btn) => {
        btn.addEventListener('click', () => {
          document.querySelectorAll('#aiRegionBtns .pill-btn').forEach((b) => b.classList.toggle('active', b === btn));
          const region = btn.dataset.ai;
          aiCols.forEach((col) => col.classList.toggle('hidden', region !== 'all' && col.dataset.aiCol !== region));
          aiGrid.style.gridTemplateColumns = region === 'all' ? '' : '1fr';
        });
      });

      const togglePoliciesBtn = document.getElementById('togglePoliciesBtn');
      let policiesOpen = true;
      togglePoliciesBtn.addEventListener('click', () => {
        policiesOpen = !policiesOpen;
        document.querySelectorAll('details.policy-item').forEach((d) => { d.open = policiesOpen; });
        togglePoliciesBtn.textContent = policiesOpen ? '全部折叠' : '全部展开';
      });

      const searchInput = document.getElementById('searchInput');
      const searchCount = document.getElementById('searchCount');
      searchInput.addEventListener('input', (e) => {
        const q = e.target.value.trim().toLowerCase();
        const blocks = document.querySelectorAll('[data-searchable]');
        let hits = 0;
        blocks.forEach((el) => {
          if (!q) { el.classList.remove('search-dim', 'search-hit'); return; }
          const match = el.textContent.toLowerCase().includes(q);
          if (match) hits++;
          el.classList.toggle('search-dim', !match);
          el.classList.toggle('search-hit', match);
        });
        searchCount.textContent = q ? ('命中 ' + hits + ' 处') : '';
      });

      const root = document.documentElement;
      const colorToggle = document.getElementById('colorToggle');
      const themeToggle = document.getElementById('themeToggle');
      colorToggle.addEventListener('click', () => {
        const intl = root.classList.toggle('intl-colors');
        colorToggle.textContent = intl ? '绿涨红跌' : '红涨绿跌';
      });
      themeToggle.addEventListener('click', () => {
        const dark = root.classList.toggle('dark');
        themeToggle.textContent = dark ? '浅色晨报' : '深色终端';
      });
      document.getElementById('printBtn').addEventListener('click', () => window.print());

      document.querySelectorAll('#riskList input[type="checkbox"]').forEach((cb) => {
        cb.addEventListener('change', () => cb.closest('.risk-item').classList.toggle('checked', cb.checked));
      });

      const now = new Date();
      const bjDate = new Date(now.getTime() + (now.getTimezoneOffset() + 480) * 60000);
      const bjDayNum = bjDate.getFullYear() * 10000 + (bjDate.getMonth() + 1) * 100 + bjDate.getDate();
      const targetDayNum = __YEAR__ * 10000 + __MONTH__ * 100 + __DAY__;
      const isToday = bjDayNum === targetDayNum;
      const isPast = bjDayNum > targetDayNum;
      const bjHour = bjDate.getHours() + bjDate.getMinutes() / 60;
      const hh = String(bjDate.getHours()).padStart(2, '0');
      const mm = String(bjDate.getMinutes()).padStart(2, '0');
      const clockEl = document.getElementById('bjClockLabel');
      if (isToday) clockEl.textContent = '北京时间当前：' + hh + ':' + mm + ' (UTC+8)';
      else if (isPast) clockEl.textContent = '历史归档 · ' + __YEAR__ + '-' + String(__MONTH__).padStart(2, '0') + '-' + String(__DAY__).padStart(2, '0');
      document.querySelectorAll('#timelineList .timeline-item').forEach((item) => {
        const start = parseFloat(item.dataset.start);
        const end = parseFloat(item.dataset.end);
        const badge = item.querySelector('.tl-status');
        badge.classList.remove('status-upcoming', 'status-live', 'status-done');
        if (isPast) { badge.textContent = '已归档'; badge.classList.add('status-done'); }
        else if (isToday && bjHour >= end) { badge.textContent = '已结束'; badge.classList.add('status-done'); }
        else if (isToday && bjHour >= start && bjHour < end) { badge.textContent = '进行中'; badge.classList.add('status-live'); }
        else { badge.textContent = start >= 27 ? '核心焦点' : '待开启'; badge.classList.add('status-upcoming'); }
      });
    })();

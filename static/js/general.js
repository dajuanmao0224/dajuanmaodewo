// 公共通用方法

/*** 页面提示 ***/
// 提示框
function showToast(message, type = 'success', duration = 1500) {
  const toast = document.getElementById('toast')
  if (!toast) return

  toast.textContent = message
  // 清除旧类型
  toast.classList.remove('success', 'error', 'warning', 'info');

  // 添加新类型
  toast.classList.add(type);
  toast.classList.add('show');

  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.classList.remove('show');
  }, duration);
}

/*** 卡片效果 ***/
// 失效卡片删除方法
function removeCardWithAnimation(card) {
  if (!card) return;

  // 固定当前高度（避免瞬间塌陷）
  card.style.height = card.offsetHeight + "px";

  // 强制重绘（关键）
  card.offsetHeight;

  // 添加动画类
  card.classList.add("removing");

  // 动画结束后彻底删除 DOM
  setTimeout(() => {
    card.remove();
  }, 350); // 要和 CSS 过渡时间一致
}

/*** 搜索 ***/
// 搜索请求
function doSearch(renderFn, currentPage = 1, pageSize = 10) {
  const keyword = searchInput.value
  const tag_ids = getSelectedTagIds()

  // 清空搜索页面
  resultsContainer.innerHTML = ''

  fetch('/general/api/search/function', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({ keyword, tag_ids, page: currentPage, page_size: pageSize, resource_type_id: resourceTypeId})
  }).then(res => res.json())
    .then(res => {
      if (!res.success) return
      if (!Array.isArray(res.data.list) || res.data.list.length === 0) {
        showToast('暂无更多数据', 'warning')
        return
      }
      // 调用外部传入的渲染函数
      if (typeof renderFn === 'function') {
        renderFn(res.data, 'search');
      } else {
        console.warn('doSearch: renderFn 不是函数');
      }
      showToast('搜索成功');
      })
}

// 搜索分页
function renderPagination(renderFn, searchData) {
  const { page, total_pages } = searchData

  let pagEl = document.getElementById('pagination')
  if (!pagEl) {
    pagEl = document.createElement('div')
    pagEl.id = 'pagination'
    pagEl.className = 'pagination'
    resultsContainer.parentNode.appendChild(pagEl)
  }

  pagEl.innerHTML = ''

  const createBtn = (text, targetPage, disabled = false, active = false) => {
    const btn = document.createElement('button')
    btn.textContent = text
    btn.disabled = disabled
    if (active) btn.classList.add('active')

    btn.onclick = () => {
      if (disabled || targetPage === currentPage) return
      currentPage = targetPage
      doSearch(renderFn, currentPage)
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }

    return btn
  }

  // 首页 / 上一页
  pagEl.appendChild(createBtn('<<', 1, page === 1))
  pagEl.appendChild(createBtn('<', page - 1, page === 1))

  // 中间页码（最多 5 个）
  const windowSize = 5
  let start = Math.max(1, page - Math.floor(windowSize / 2))
  let end = start + windowSize - 1

  if (end > total_pages) {
    end = total_pages
    start = Math.max(1, end - windowSize + 1)
  }

  for (let i = start; i <= end; i++) {
    pagEl.appendChild(
      createBtn(i, i, false, i === page)
    )
  }

  // 下一页 / 尾页
  pagEl.appendChild(createBtn('>', page + 1, page === total_pages))
  pagEl.appendChild(createBtn('>>', total_pages, page === total_pages))
}
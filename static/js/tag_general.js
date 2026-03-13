// 渲染标签 增减按钮用于修改标签 + 弹窗复用逻辑
function renderFilters(categories, containerId = 'filter-container', activeTagIds = []) {
  const container = document.getElementById(containerId)
  container.innerHTML = ''

  categories.forEach(cat => {
    const group = document.createElement('div')
    group.className = 'filter-group'
    group.dataset.categoryId = cat.category_id

    // 弹窗默认展开
    if (containerId === 'filter-container-pop') {
      group.classList.add('open')
    }

    // 渲染每个标签
    const tagsHtml = cat.tags.map(t => {
      const isActive = activeTagIds.includes(t.id) ? 'active' : ''
      return `<div class="tag ${isActive}" data-tag-id="${t.id}">${t.name}</div>`
    }).join('')

    // 如果是非弹窗容器，增加增删按钮
    const opsHtml = containerId !== 'filter-container-pop'
      ? `<div class="tag-ops">
           <button class="tag-op-btn tag-add">＋</button>
           <button class="tag-op-btn tag-remove">－</button>
           <button class="tag-op-btn tag-modify">M</button>
         </div>`
      : ''

    group.innerHTML = `
      <div class="filter-title">
        <span>${cat.category_name}</span>
        <span class="arrow">▼</span>
      </div>

      <div class="tags">
        ${tagsHtml}
        ${opsHtml}
      </div>
    `

    container.appendChild(group)
  })

  bindFilterEvents(containerId)
}

// 折叠和增删标签 + 弹窗复用逻辑
let filterContainerPopEventListener = null; // 用来存储事件监听器引用
function bindFilterEvents(containerId = 'filter-container') {
  const container = document.getElementById(containerId)

  // 移除现有的事件监听器，防止重复绑定
  if (filterContainerPopEventListener) {
    container.removeEventListener('click', filterContainerPopEventListener)
  }

  // 事件监听器
  filterContainerPopEventListener = (e) => {
    const group = e.target.closest('.filter-group')
    if (!group) return

    // 展开 / 收起
    if (e.target.classList.contains('filter-title') || e.target.closest('.filter-title')) {
      group.classList.toggle('open')
      return
    }

    // 标签点击
    const tag = e.target.closest('.tag')
    if (tag) {
      e.stopPropagation()
      const tags = group.querySelectorAll('.tag')
      const isActive = tag.classList.contains('active')

      tags.forEach(t => t.classList.remove('active'))
      if (!isActive) {
        tag.classList.add('active')
      }
      return
    }

    // 新增标签
    if (e.target.classList.contains('tag-add')) {
      e.stopPropagation()
      const tagsBox = group.querySelector('.tags')
      const categoryId = group.dataset.categoryId
      const name = prompt('请输入新标签名称')
      if (!name) return

      fetch('/general/api/tag/add', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({resource_type_id: resourceTypeId, category_id: categoryId, tag_name: name })
      }).then(r => r.json())
        .then(res => {
          if (!res.success) return alert(res.msg || '新增失败')

          const newTag = document.createElement('div')
          newTag.className = 'tag'
          newTag.dataset.tagId = res.data.id
          newTag.textContent = res.data.name

          const ops = tagsBox.querySelector('.tag-ops')
          tagsBox.insertBefore(newTag, ops)
        })
        .catch(err => console.error(err))
      return
    }

    // 修改标签
    if (e.target.classList.contains('tag-modify')) {
      e.stopPropagation()

      const activeTag = group.querySelector('.tag.active')
      if (!activeTag) return alert('请先选中一个标签')

      const oldName = activeTag.textContent
      const tagId = activeTag.dataset.tagId


      const newName = prompt('修改标签名称', oldName)
      if (!newName || newName === oldName) return

      fetch('/general/api/tag/modify', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          tag_id: tagId,
          tag_name: newName
        })
      })
      .then(r => r.json())
      .then(res => {
        if (!res.success) return alert(res.msg || '修改失败')
        // 更新前端显示
        activeTag.textContent = newName
        // 同步更新页面所有相同标签
        document.querySelectorAll('.tag, .tag-item, .video-tag-item').forEach(tag => {
          if (tag.textContent.trim() === oldName) {
            tag.textContent = newName
          }
        })
      })
      .catch(err => console.error(err))
    }

    // 删除标签
    if (e.target.classList.contains('tag-remove')) {
      e.stopPropagation()
      const activeTag = group.querySelector('.tag.active')
      if (!activeTag) return alert('请先选中一个标签')

      if (!confirm(`确定删除标签「${activeTag.textContent}」吗？`)) return
      const tagId = activeTag.dataset.tagId
      const tagName = activeTag.textContent

      fetch('/general/api/tag/delete', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ tag_id: tagId })
      }).then(r => r.json())
        .then(res => {
          if (!res.success) return alert('删除失败')
          // 更新前端显示
          activeTag.remove()
          // 同步更新页面所有相同标签
          document.querySelectorAll('.tag, .tag-item, .video-tag-item').forEach(tag => {
            if (tag.textContent.trim() === tagName.trim()) {
              tag.remove()
            }
          })
        })
        .catch(err => console.error(err))
    }
  }
  // 绑定新的事件监听器
  container.addEventListener('click', filterContainerPopEventListener)
}
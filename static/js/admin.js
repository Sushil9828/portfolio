/**
 * Admin Dashboard - No-Code Customization
 */

const API = {
    get: (url) => fetch(url, { credentials: 'same-origin' }).then(r => r.json()),
    post: (url, data) => fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'same-origin',
        body: JSON.stringify(data)
    }).then(r => r.json()),
    put: (url, data) => fetch(url, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'same-origin',
        body: JSON.stringify(data)
    }).then(r => r.json()),
    delete: (url) => fetch(url, { method: 'DELETE', credentials: 'same-origin' }).then(r => r.json())
};

// Tab switching
document.querySelectorAll('.admin-tab').forEach(tab => {
    tab.addEventListener('click', (e) => {
        e.preventDefault();
        document.querySelectorAll('.admin-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.admin-tab-content').forEach(c => c.style.display = 'none');
        tab.classList.add('active');
        const id = tab.dataset.tab;
        document.getElementById('tab-' + id).style.display = 'block';
        if (id === 'members') loadMembers();
        if (id === 'gallery') loadGallery();
        if (id === 'timeline') loadMilestones();
        if (id === 'settings') loadSettings();
    });
});

// --- Members ---
let projectsData = [];

function loadMembers() {
    API.get('/admin/api/members').then(members => {
        const tbody = document.querySelector('#membersTable tbody');
        tbody.innerHTML = members.map(m => `
            <tr>
                <td><img src="${m.photo_path || 'https://ui-avatars.com/api/?name=' + encodeURIComponent(m.name) + '&size=96'}" alt=""></td>
                <td>${escapeHtml(m.name)}</td>
                <td>${escapeHtml(m.title)}</td>
                <td class="actions">
                    <button onclick="editMember(${m.id})">Edit</button>
                    <button class="danger" onclick="deleteMember(${m.id})">Delete</button>
                </td>
            </tr>
        `).join('');
    }).catch(() => location.href = '/admin/login');
}

function escapeHtml(s) {
    const div = document.createElement('div');
    div.textContent = s;
    return div.innerHTML;
}

function openMemberModal(member = null) {
    document.getElementById('memberModalTitle').textContent = member ? 'Edit Member' : 'Add Member';
    document.getElementById('memberId').value = member ? member.id : '';
    document.getElementById('memberSlug').value = member ? member.slug : '';
    document.getElementById('memberName').value = member ? member.name : '';
    document.getElementById('memberTitle').value = member ? member.title : '';
    document.getElementById('memberPhotoPath').value = member ? (member.photo_path || '') : '';
    document.getElementById('memberBio').value = member ? (member.bio || '') : '';
    document.getElementById('memberAchievements').value = Array.isArray(member?.achievements) ? member.achievements.join('\n') : '';
    document.getElementById('memberSocial').value = typeof member?.social_links === 'object' ? JSON.stringify(member.social_links, null, 2) : '{}';
    const template = member?.profile_template || 'template_default';
    document.getElementById('memberTemplate').value = template;
    updateTemplateChoices('profileTemplateChoices', template);
    projectsData = member?.projects && Array.isArray(member.projects) ? [...member.projects] : [];
    renderProjectsList();
    document.getElementById('memberModal').style.display = 'flex';
}

function updateTemplateChoices(containerId, value) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.querySelectorAll('.template-card').forEach(card => {
        const v = card.dataset.value;
        card.classList.toggle('selected', v === value);
    });
}

// Template card click handling
document.querySelectorAll('.template-choices').forEach(container => {
    const targetId = container.dataset.target;
    container.addEventListener('click', (e) => {
        const card = e.target.closest('.template-card');
        if (!card) return;
        const value = card.dataset.value;
        const target = document.getElementById(targetId);
        if (target) target.value = value;
        updateTemplateChoices(container.id, value);
    });
});

function renderProjectsList() {
    const list = document.getElementById('projectsList');
    list.innerHTML = projectsData.map((p, i) => `
        <div class="project-row" style="display:flex;gap:0.5rem;margin-bottom:0.5rem;align-items:center">
            <input type="text" placeholder="Name" value="${escapeHtml(p.name || '')}" data-idx="${i}" data-field="name" style="flex:1">
            <input type="text" placeholder="Link" value="${escapeHtml(p.link || '')}" data-idx="${i}" data-field="link" style="flex:1">
            <input type="text" placeholder="Tags (comma)" value="${(p.tags || []).join(', ')}" data-idx="${i}" data-field="tags" style="flex:1">
            <button type="button" class="danger" onclick="removeProject(${i})">×</button>
        </div>
    `).join('');
    list.querySelectorAll('input').forEach(inp => {
        inp.addEventListener('change', (e) => {
            const idx = parseInt(e.target.dataset.idx);
            const field = e.target.dataset.field;
            if (field === 'tags') {
                projectsData[idx][field] = e.target.value.split(',').map(t => t.trim()).filter(Boolean);
            } else {
                projectsData[idx][field] = e.target.value;
            }
        });
    });
}

function removeProject(i) {
    projectsData.splice(i, 1);
    renderProjectsList();
}

document.getElementById('btnAddProject').addEventListener('click', () => {
    projectsData.push({ name: '', link: '', tags: [] });
    renderProjectsList();
});

function editMember(id) {
    API.get('/admin/api/members').then(members => {
        const m = members.find(x => x.id === id);
        if (m) openMemberModal(m);
    });
}

async function deleteMember(id) {
    if (!confirm('Remove this member?')) return;
    await API.delete(`/admin/api/members/${id}`);
    loadMembers();
}

document.getElementById('btnAddMember').addEventListener('click', () => openMemberModal());

document.getElementById('memberForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('memberId').value;
    const data = {
        slug: document.getElementById('memberSlug').value,
        name: document.getElementById('memberName').value,
        title: document.getElementById('memberTitle').value,
        photo_path: document.getElementById('memberPhotoPath').value,
        bio: document.getElementById('memberBio').value,
        achievements: document.getElementById('memberAchievements').value.split('\n').map(s => s.trim()).filter(Boolean),
        projects: projectsData,
        social_links: (() => { try { return JSON.parse(document.getElementById('memberSocial').value); } catch { return {}; } })(),
        profile_template: document.getElementById('memberTemplate').value || 'template_default'
    };
    if (id) {
        await API.put(`/admin/api/members/${id}`, data);
    } else {
        await API.post('/admin/api/members', data);
    }
    document.getElementById('memberModal').style.display = 'none';
    loadMembers();
});

document.getElementById('memberFormCancel').addEventListener('click', () => document.getElementById('memberModal').style.display = 'none');
document.getElementById('memberModalClose').addEventListener('click', () => document.getElementById('memberModal').style.display = 'none');

// Profile photo upload
document.getElementById('profilePhotoZone').addEventListener('click', () => document.getElementById('profilePhoto').click());
document.getElementById('profilePhoto').addEventListener('change', async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append('file', f);
    const res = await fetch('/admin/api/upload/profile', { method: 'POST', credentials: 'same-origin', body: fd });
    const json = await res.json();
    if (json.path) {
        document.getElementById('memberPhotoPath').value = json.path;
        document.getElementById('profilePhotoLabel').textContent = 'Photo uploaded';
    }
});

// --- Gallery ---
function loadGallery() {
    API.get('/admin/api/gallery').then(items => {
        const list = document.getElementById('galleryList');
        if (!Array.isArray(items) || items.length === 0) {
            list.innerHTML = '<p style="color:var(--admin-muted)">No items. Upload above.</p>';
            return;
        }
        list.innerHTML = items.map(item => `
            <div style="position:relative">
                ${item.media_type === 'video' ? `<video src="${item.file_path}" style="width:100%;border-radius:8px" muted></video>` : `<img src="${item.file_path}" style="width:100%;border-radius:8px">`}
                <button class="danger" style="position:absolute;top:4px;right:4px;padding:0.25rem 0.5rem" onclick="deleteGalleryItem(${item.id})">×</button>
            </div>
        `).join('');
    }).catch(() => {});
}

async function deleteGalleryItem(id) {
    await API.delete(`/admin/api/gallery/${id}`);
    loadGallery();
}

// Gallery upload
document.getElementById('galleryUploadZone').addEventListener('click', () => document.getElementById('galleryFile').click());
document.getElementById('galleryFile').addEventListener('change', async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    const fd = new FormData();
    fd.append('file', f);
    fd.append('title', f.name.replace(/\.[^/.]+$/, ''));
    fd.append('layout_template', document.getElementById('galleryLayout').value || 'layout_default');
    try {
        const res = await fetch('/admin/api/upload/gallery', { method: 'POST', credentials: 'same-origin', body: fd });
        const json = await res.json();
        if (json.id) loadGallery();
        else alert(json.error || 'Upload failed');
    } catch (err) {
        alert('Upload failed');
    }
    e.target.value = '';
});

// --- Milestones ---
function loadMilestones() {
    API.get('/admin/api/milestones').then(milestones => {
        const list = document.getElementById('milestonesList');
        list.innerHTML = milestones.map(m => `
            <div class="admin-card" style="margin-bottom:0.5rem;display:flex;justify-content:space-between;align-items:center">
                <div>
                    <strong>${escapeHtml(m.title)}</strong> — ${m.milestone_date}
                </div>
                <div>
                    <button onclick="editMilestone(${m.id})">Edit</button>
                    <button class="danger" onclick="deleteMilestone(${m.id})">×</button>
                </div>
            </div>
        `).join('') || '<p style="color:var(--admin-muted)">No milestones. Add one.</p>';
    });
}

function openMilestoneModal(milestone = null) {
    document.getElementById('milestoneId').value = milestone ? milestone.id : '';
    document.getElementById('milestoneDate').value = milestone ? milestone.milestone_date : '';
    document.getElementById('milestoneTitle').value = milestone ? milestone.title : '';
    document.getElementById('milestoneDesc').value = milestone ? (milestone.description || '') : '';
    document.getElementById('milestoneModal').style.display = 'flex';
}

async function editMilestone(id) {
    const milestones = await API.get('/admin/api/milestones');
    const m = milestones.find(x => x.id === id);
    if (m) openMilestoneModal(m);
}

async function deleteMilestone(id) {
    if (!confirm('Delete this milestone?')) return;
    await API.delete(`/admin/api/milestones/${id}`);
    loadMilestones();
}

document.getElementById('btnAddMilestone').addEventListener('click', () => openMilestoneModal());
document.getElementById('milestoneForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('milestoneId').value;
    const data = {
        milestone_date: document.getElementById('milestoneDate').value,
        title: document.getElementById('milestoneTitle').value,
        description: document.getElementById('milestoneDesc').value
    };
    if (id) {
        await API.put(`/admin/api/milestones/${id}`, data);
    } else {
        await API.post('/admin/api/milestones', data);
    }
    document.getElementById('milestoneModal').style.display = 'none';
    loadMilestones();
});
document.getElementById('milestoneModalClose').addEventListener('click', () => document.getElementById('milestoneModal').style.display = 'none');

// --- Settings ---
function loadSettings() {
    API.get('/admin/api/settings').then(s => {
        if (s.primary_color) document.getElementById('setting_primary_color').value = s.primary_color;
        if (s.secondary_color) document.getElementById('setting_secondary_color').value = s.secondary_color;
        if (s.accent_color) document.getElementById('setting_accent_color').value = s.accent_color;
        if (s.hero_title) document.getElementById('setting_hero_title').value = s.hero_title;
        if (s.hero_subtitle) document.getElementById('setting_hero_subtitle').value = s.hero_subtitle;
        if (s.font_family) document.getElementById('setting_font_family').value = s.font_family;
    });
}

document.getElementById('btnSaveSettings').addEventListener('click', async () => {
    const data = {
        primary_color: document.getElementById('setting_primary_color').value,
        secondary_color: document.getElementById('setting_secondary_color').value,
        accent_color: document.getElementById('setting_accent_color').value,
        hero_title: document.getElementById('setting_hero_title').value,
        hero_subtitle: document.getElementById('setting_hero_subtitle').value,
        font_family: document.getElementById('setting_font_family').value
    };
    await API.post('/admin/api/settings', data);
    alert('Settings saved!');
});

// Initial load
loadMembers();


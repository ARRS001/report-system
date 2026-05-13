// API helpers
const API = {
  get: url => fetch(url).then(r => r.json()),
  post: (url, data) => fetch(url, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}).then(r => r.json()),
  put: (url, data) => fetch(url, {method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}).then(r => r.json()),
  del: url => fetch(url, {method:'DELETE'}).then(r => r.json()),
  upload: (url, file) => { const fd=new FormData(); fd.append('file',file); return fetch(url,{method:'POST',body:fd}).then(r=>r.json()); }
};

// Navigation
document.querySelectorAll('.nav button').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav button').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById('page-' + btn.dataset.page).classList.add('active');
    loadPageData(btn.dataset.page);
  });
});

function loadPageData(page) {
  if (page === 'inspectors') loadInspectors();
  else if (page === 'inspections') loadInspections();
  else if (page === 'reports') loadReports();
  else if (page === 'templates') loadTemplates();
}

// ========== Inspectors ==========
function loadInspectors() {
  API.get('/api/inspectors/').then(data => {
    const tbody = document.getElementById('inspector-table-body');
    if (!data.length) { tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#999">暂无数据</td></tr>'; return; }
    tbody.innerHTML = data.map(i => `
      <tr>
        <td>${i.name}</td><td>${i.employee_no||'-'}</td><td>${i.phone||'-'}</td><td>${i.email||'-'}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editInspector(${i.id})">编辑</button>
          <button class="btn btn-danger btn-sm" onclick="deleteInspector(${i.id})">删除</button>
        </td>
      </tr>`).join('');
  });
}

function openInspectorForm(id) {
  const form = document.getElementById('inspector-form');
  if (!document.getElementById('inspector-modal')) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.id = 'inspector-modal';
    modal.innerHTML = `<div class="modal">
      <h3 id="inspector-form-title">验货员信息</h3>
      <form id="inspector-form-el">
        <input type="hidden" id="inspector-id">
        <div class="form-row">
          <div class="form-group"><label>姓名 *</label><input id="inspector-name" required></div>
          <div class="form-group"><label>工号</label><input id="inspector-no"></div>
        </div>
        <div class="form-row">
          <div class="form-group"><label>电话</label><input id="inspector-phone"></div>
          <div class="form-group"><label>邮箱</label><input id="inspector-email"></div>
        </div>
        <div style="margin-top:16px;display:flex;gap:8px;justify-content:flex-end">
          <button type="button" class="btn btn-outline" onclick="closeInspectorForm()">取消</button>
          <button type="submit" class="btn btn-primary">保存</button>
        </div>
      </form></div>`;
    document.body.appendChild(modal);
  }
  const modal = document.getElementById('inspector-modal');
  modal.classList.add('active');

  if (id) {
    document.getElementById('inspector-form-title').textContent = '编辑验货员';
    API.get('/api/inspectors/' + id).then(data => {
      document.getElementById('inspector-id').value = data.id;
      document.getElementById('inspector-name').value = data.name||'';
      document.getElementById('inspector-no').value = data.employee_no||'';
      document.getElementById('inspector-phone').value = data.phone||'';
      document.getElementById('inspector-email').value = data.email||'';
    });
  } else {
    document.getElementById('inspector-form-title').textContent = '新建验货员';
    document.getElementById('inspector-id').value = '';
    document.getElementById('inspector-name').value = '';
    document.getElementById('inspector-no').value = '';
    document.getElementById('inspector-phone').value = '';
    document.getElementById('inspector-email').value = '';
  }

  document.getElementById('inspector-form-el').onsubmit = e => {
    e.preventDefault();
    const data = {
      name: document.getElementById('inspector-name').value,
      employee_no: document.getElementById('inspector-no').value,
      phone: document.getElementById('inspector-phone').value,
      email: document.getElementById('inspector-email').value,
    };
    const id = document.getElementById('inspector-id').value;
    const promise = id ? API.put('/api/inspectors/' + id, data) : API.post('/api/inspectors/', data);
    promise.then(() => { closeInspectorForm(); loadInspectors(); });
  };
}

function closeInspectorForm() { document.getElementById('inspector-modal').classList.remove('active'); }
function editInspector(id) { openInspectorForm(id); }
function deleteInspector(id) { if(confirm('确认删除?')) API.del('/api/inspectors/'+id).then(loadInspectors); }

// ========== Inspections ==========
let currentItems = [], currentParts = [], currentTemps = [];

function loadInspections() {
  API.get('/api/inspections/').then(data => {
    const tbody = document.getElementById('inspection-table-body');
    if (!data.length) { tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;color:#999">暂无数据</td></tr>'; return; }
    tbody.innerHTML = data.map(insp => `
      <tr>
        <td>${insp.report_no||'-'}</td>
        <td>${insp.inspection_date||'-'}</td>
        <td>${insp.product_name||'-'}</td>
        <td>${insp.inspector ? insp.inspector.name : '-'}</td>
        <td>${insp.sample_qty||'-'}</td>
        <td><span class="badge ${insp.status==='completed'?'badge-done':'badge-draft'}">${insp.status==='completed'?'已完成':'草稿'}</span></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editInspection(${insp.id})">编辑</button>
          <button class="btn btn-success btn-sm" onclick="generateReport(${insp.id})">生成报告</button>
          <button class="btn btn-danger btn-sm" onclick="deleteInspection(${insp.id})">删除</button>
        </td>
      </tr>`).join('');
  });
}

function openInspectionForm(id) {
  const modal = document.getElementById('inspection-modal');
  modal.classList.add('active');
  currentItems = []; currentParts = []; currentTemps = [];

  // Load inspectors for dropdown
  API.get('/api/inspectors/').then(data => {
    document.getElementById('insp-inspector_id').innerHTML = data.map(i => `<option value="${i.id}">${i.name}</option>`).join('');
  });

  document.getElementById('inspection-form').onsubmit = e => {
    e.preventDefault();
    saveInspection();
  };

  if (id) {
    document.getElementById('inspection-form-title').textContent = '编辑验货记录';
    API.get('/api/inspections/' + id).then(data => {
      document.getElementById('insp-id').value = data.id;
      document.getElementById('insp-report_no').value = data.report_no||'';
      document.getElementById('insp-date').value = data.inspection_date||'';
      document.getElementById('insp-region').value = data.region||'';
      document.getElementById('insp-manufacturer').value = data.manufacturer||'';
      setTimeout(() => { document.getElementById('insp-inspector_id').value = data.inspector_id||''; }, 100);
      document.getElementById('insp-po_no').value = data.po_no||'';
      document.getElementById('insp-lot').value = data.production_lot||'';
      document.getElementById('insp-category').value = data.product_category||'冰箱';
      document.getElementById('insp-product_code').value = data.product_code||'';
      document.getElementById('insp-product_name').value = data.product_name||'';
      document.getElementById('insp-order_qty').value = data.order_qty||'';
      document.getElementById('insp-completed_qty').value = data.completed_qty||'';
      document.getElementById('insp-sample_qty').value = data.sample_qty||'';
      document.getElementById('insp-cr').value = data.cr_aql||'0';
      document.getElementById('insp-ma').value = data.ma_aql||'1.0';
      document.getElementById('insp-mi').value = data.mi_aql||'2.5';

      // Load items, parts, temps
      currentItems = (data.items||[]).map(it => ({id:it.id,category:it.category||'',item_name:it.item_name||'',standard_value:it.standard_value||'',actual_result:it.actual_result||'',result_photo_path:it.result_photo_path||'',defect_photo_path:it.defect_photo_path||'',result:it.result||''}));
      currentParts = (data.key_parts||[]).map(p => ({id:p.id,part_position:p.part_position||'',part_name:p.part_name||'',part_spec:p.part_spec||'',supplier:p.supplier||'',sample_photo_path:p.sample_photo_path||'',production_photo_path:p.production_photo_path||'',result:p.result||''}));
      currentTemps = (data.temp_records||[]).map(t => ({id:t.id,serial_no:t.serial_no||'',fridge_temp:t.fridge_temp||'',freezer_temp:t.freezer_temp||'',gear_position:t.gear_position||''}));
      renderItems(); renderParts(); renderTemps();
    });
  } else {
    document.getElementById('inspection-form-title').textContent = '新建验货记录';
    document.getElementById('insp-id').value = '';
    ['insp-report_no','insp-date','insp-region','insp-manufacturer','insp-po_no','insp-lot','insp-product_code','insp-product_name','insp-order_qty','insp-completed_qty','insp-sample_qty'].forEach(id => document.getElementById(id).value = '');
    document.getElementById('insp-category').value = '冰箱';
    document.getElementById('insp-cr').value = '0';
    document.getElementById('insp-ma').value = '1.0';
    document.getElementById('insp-mi').value = '2.5';
    renderItems(); renderParts(); renderTemps();
  }
}

function closeInspectionForm() { document.getElementById('inspection-modal').classList.remove('active'); }
function editInspection(id) { openInspectionForm(id); }

function deleteInspection(id) {
  if (confirm('确认删除此验货记录?')) API.del('/api/inspections/' + id).then(loadInspections);
}

function saveInspection() {
  const data = {
    report_no: document.getElementById('insp-report_no').value,
    inspection_date: document.getElementById('insp-date').value,
    region: document.getElementById('insp-region').value,
    manufacturer: document.getElementById('insp-manufacturer').value,
    inspector_id: parseInt(document.getElementById('insp-inspector_id').value) || null,
    po_no: document.getElementById('insp-po_no').value,
    production_lot: document.getElementById('insp-lot').value,
    product_category: document.getElementById('insp-category').value,
    product_code: document.getElementById('insp-product_code').value,
    product_name: document.getElementById('insp-product_name').value,
    order_qty: parseFloat(document.getElementById('insp-order_qty').value) || 0,
    completed_qty: parseFloat(document.getElementById('insp-completed_qty').value) || 0,
    sample_qty: parseFloat(document.getElementById('insp-sample_qty').value) || 0,
    cr_aql: document.getElementById('insp-cr').value,
    ma_aql: document.getElementById('insp-ma').value,
    mi_aql: document.getElementById('insp-mi').value,
    items: currentItems.map((it, i) => ({...it, sort_order: i})),
    key_parts: currentParts.map((p, i) => ({...p, sort_order: i})),
    temp_records: currentTemps.map(t => ({...t})),
  };
  const id = document.getElementById('insp-id').value;
  const promise = id ? API.put('/api/inspections/' + id, data) : API.post('/api/inspections/', data);
  promise.then(() => { closeInspectionForm(); loadInspections(); });
}

// Items
function addItemRow() { currentItems.push({category:'',item_name:'',standard_value:'',actual_result:'',result_photo_path:'',defect_photo_path:'',result:'OK'}); renderItems(); }
function removeItem(idx) { currentItems.splice(idx, 1); renderItems(); }
function updateItem(idx, field, val) { currentItems[idx][field] = val; }

function renderItems() {
  document.getElementById('items-container').innerHTML = currentItems.map((it, i) => `
    <div class="item-row">
      <div class="form-group" style="min-width:80px"><label>类别</label><input value="${it.category||''}" onchange="updateItem(${i},'category',this.value)"></div>
      <div class="form-group" style="min-width:120px"><label>检验项目</label><input value="${it.item_name||''}" onchange="updateItem(${i},'item_name',this.value)"></div>
      <div class="form-group" style="min-width:150px"><label>基准值</label><textarea onchange="updateItem(${i},'standard_value',this.value)">${it.standard_value||''}</textarea></div>
      <div class="form-group" style="min-width:150px"><label>实测确认</label><textarea onchange="updateItem(${i},'actual_result',this.value)">${it.actual_result||''}</textarea></div>
      <div class="form-group" style="min-width:80px"><label>判定</label><select onchange="updateItem(${i},'result',this.value)"><option ${it.result==='OK'?'selected':''}>OK</option><option ${it.result==='NG'?'selected':''}>NG</option></select></div>
      <div class="form-group" style="min-width:100px">
        <label>实测照片</label>
        <input type="file" accept="image/*" onchange="uploadItemPhoto(${i},'result_photo_path',this)">
        ${it.result_photo_path ? `<img src="${it.result_photo_path.startsWith('/') ? it.result_photo_path : '/static/uploads/' + it.result_photo_path.split('uploads/').pop()}" class="photo-preview" style="margin-top:4px">` : ''}
      </div>
      <div class="form-group" style="min-width:100px">
        <label>不良照片</label>
        <input type="file" accept="image/*" onchange="uploadItemPhoto(${i},'defect_photo_path',this)">
        ${it.defect_photo_path ? `<img src="${it.defect_photo_path.startsWith('/') ? it.defect_photo_path : '/static/uploads/' + it.defect_photo_path.split('uploads/').pop()}" class="photo-preview" style="margin-top:4px">` : ''}
      </div>
      <button type="button" class="btn btn-danger btn-sm" style="margin-top:20px" onclick="removeItem(${i})">×</button>
    </div>`).join('');
}

function uploadItemPhoto(idx, field, input) {
  if (!input.files[0]) return;
  API.upload('/api/photos/upload', input.files[0]).then(res => {
    updateItem(idx, field, res.path);
    renderItems();
  });
}

// Parts
function addPartRow() { currentParts.push({part_position:'',part_name:'',part_spec:'',supplier:'',sample_photo_path:'',production_photo_path:'',result:'OK'}); renderParts(); }
function removePart(idx) { currentParts.splice(idx, 1); renderParts(); }
function updatePart(idx, field, val) { currentParts[idx][field] = val; }

function uploadPartPhoto(idx, field, input) {
  if (!input.files[0]) return;
  API.upload('/api/photos/upload', input.files[0]).then(res => {
    updatePart(idx, field, res.path);
    renderParts();
  });
}

function renderParts() {
  document.getElementById('parts-container').innerHTML = currentParts.map((p, i) => `
    <div class="item-row">
      <div class="form-group" style="min-width:120px"><label>部品位置</label><input value="${p.part_position||''}" onchange="updatePart(${i},'part_position',this.value)"></div>
      <div class="form-group" style="min-width:120px"><label>部品名称</label><input value="${p.part_name||''}" onchange="updatePart(${i},'part_name',this.value)"></div>
      <div class="form-group" style="min-width:150px"><label>规格/编号</label><textarea onchange="updatePart(${i},'part_spec',this.value)">${p.part_spec||''}</textarea></div>
      <div class="form-group" style="min-width:100px"><label>供应商</label><input value="${p.supplier||''}" onchange="updatePart(${i},'supplier',this.value)"></div>
      <div class="form-group" style="min-width:100px">
        <label>样品写真</label>
        <input type="file" accept="image/*" onchange="uploadPartPhoto(${i},'sample_photo_path',this)">
        ${p.sample_photo_path ? `<img src="/static/uploads/${p.sample_photo_path.split('uploads/').pop()}" class="photo-preview" style="margin-top:4px">` : ''}
      </div>
      <div class="form-group" style="min-width:100px">
        <label>量产写真</label>
        <input type="file" accept="image/*" onchange="uploadPartPhoto(${i},'production_photo_path',this)">
        ${p.production_photo_path ? `<img src="/static/uploads/${p.production_photo_path.split('uploads/').pop()}" class="photo-preview" style="margin-top:4px">` : ''}
      </div>
      <div class="form-group" style="min-width:80px"><label>判定</label><select onchange="updatePart(${i},'result',this.value)"><option ${p.result==='OK'?'selected':''}>OK</option><option ${p.result==='NG'?'selected':''}>NG</option></select></div>
      <button type="button" class="btn btn-danger btn-sm" style="margin-top:20px" onclick="removePart(${i})">×</button>
    </div>`).join('');
}

// Temps
function addTempRow() { currentTemps.push({serial_no:'',fridge_temp:'',freezer_temp:'',gear_position:'5档'}); renderTemps(); }
function removeTemp(idx) { currentTemps.splice(idx, 1); renderTemps(); }
function updateTemp(idx, field, val) { currentTemps[idx][field] = val; }

function renderTemps() {
  document.getElementById('temps-container').innerHTML = currentTemps.map((t, i) => `
    <div class="item-row">
      <div class="form-group"><label>序号</label><span style="padding:8px">${i+1}</span></div>
      <div class="form-group"><label>制造番号</label><input value="${t.serial_no||''}" onchange="updateTemp(${i},'serial_no',this.value)"></div>
      <div class="form-group"><label>冷藏室 (℃)</label><input value="${t.fridge_temp||''}" onchange="updateTemp(${i},'fridge_temp',this.value)"></div>
      <div class="form-group"><label>冷冻室 (℃)</label><input value="${t.freezer_temp||''}" onchange="updateTemp(${i},'freezer_temp',this.value)"></div>
      <div class="form-group"><label>档位</label><input value="${t.gear_position||''}" onchange="updateTemp(${i},'gear_position',this.value)"></div>
      <button type="button" class="btn btn-danger btn-sm" style="margin-top:20px" onclick="removeTemp(${i})">×</button>
    </div>`).join('');
}

// ========== Reports ==========
function generateReport(inspectionId) {
  const btn = event.target;
  btn.textContent = '生成中...';
  btn.disabled = true;
  API.post('/api/reports/generate/' + inspectionId, {}).then(res => {
    btn.textContent = '生成报告';
    btn.disabled = false;
    if (res.path) {
      window.open('/api/reports/download/' + inspectionId, '_blank');
      loadInspections();
    }
  }).catch(() => { btn.textContent = '生成报告'; btn.disabled = false; });
}

function loadReports() {
  API.get('/api/inspections/').then(data => {
    const completed = data.filter(i => i.status === 'completed');
    const tbody = document.getElementById('report-table-body');
    if (!completed.length) { tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:#999">暂无已生成的报告</td></tr>'; return; }
    tbody.innerHTML = completed.map(insp => `
      <tr>
        <td>${insp.report_no||'-'}</td>
        <td>${insp.inspection_date||'-'}</td>
        <td>${insp.product_name||'-'}</td>
        <td>${insp.inspector ? insp.inspector.name : '-'}</td>
        <td><button class="btn btn-success btn-sm" onclick="window.open('/api/reports/download/${insp.id}','_blank')">下载报告</button></td>
      </tr>`).join('');
  });
}

// ========== Templates ==========
function loadTemplates() {
  API.get('/api/templates/').then(data => {
    const tbody = document.getElementById('template-table-body');
    // Also show local template files
    fetch('/static/uploads/').then(() => {}).catch(() => {});
    tbody.innerHTML = `
      <tr>
        <td>冰箱_检品报告模板.xlsx</td>
        <td>冰箱</td>
        <td><span class="badge badge-ok">是</span></td>
        <td><button class="btn btn-outline btn-sm" onclick="window.open('/api/templates/download/1','_blank')">下载</button></td>
      </tr>` + (data||[]).map(t => `
      <tr>
        <td>${t.name}</td><td>${t.product_category||'-'}</td>
        <td>${t.is_default ? '<span class="badge badge-ok">是</span>' : '<span class="badge badge-draft">否</span>'}</td>
        <td><button class="btn btn-outline btn-sm" onclick="window.open('/api/templates/download/'+t.id,'_blank')">下载</button>
            <button class="btn btn-danger btn-sm" onclick="deleteTemplate(${t.id})">删除</button></td>
      </tr>`).join('');
  });
}

function uploadTemplate(input) {
  if (!input.files[0]) return;
  API.upload('/api/templates/upload', input.files[0]).then(res => {
    API.post('/api/templates/', {name:res.filename, template_file_path:res.path, product_category:'', is_default:false}).then(loadTemplates);
  });
}

function deleteTemplate(id) {
  if (confirm('确认删除此模板?')) API.del('/api/templates/' + id).then(loadTemplates);
}

// Initial load
loadInspections();

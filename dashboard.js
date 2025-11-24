async function drawCharts(){
  const res = await fetch('/api/analytics');
  const data = await res.json();
  const statusCtx = document.getElementById('statusChart').getContext('2d');
  const statusLabels = Object.keys(data.status_counts);
  const statusValues = Object.values(data.status_counts);
  new Chart(statusCtx, {type:'doughnut', data:{labels:statusLabels, datasets:[{data:statusValues}]}});

  const deptCtx = document.getElementById('deptChart').getContext('2d');
  const deptLabels = Object.keys(data.dept_counts);
  const deptValues = Object.values(data.dept_counts);
  new Chart(deptCtx, {type:'bar', data:{labels:deptLabels, datasets:[{label:'Feedbacks', data:deptValues}]}});

  const catCtx = document.getElementById('catChart').getContext('2d');
  const catLabels = Object.keys(data.cat_counts);
  const catValues = Object.values(data.cat_counts);
  new Chart(catCtx, {type:'pie', data:{labels:catLabels, datasets:[{data:catValues}]}});

}

async function loadFeedback(){
  const res = await fetch('/api/get_feedback');
  const data = await res.json();
  let table = '<tr><th>Name</th><th>Dept</th><th>Category</th><th>Message</th><th>Status</th></tr>';
  data.forEach(row=>{
    table += `<tr>
      <td>${row.name || ''}</td><td>${row.department}</td><td>${row.category}</td><td>${row.message}</td>
      <td><select onchange="updateStatus(${row.id}, this.value)">
        <option ${row.status=='Pending'?'selected':''}>Pending</option>
        <option ${row.status=='In Progress'?'selected':''}>In Progress</option>
        <option ${row.status=='Resolved'?'selected':''}>Resolved</option>
      </select></td></tr>`;
  });
  document.getElementById('feedbackTable').innerHTML = table;
}

async function loadIntern(){
  const res = await fetch('/api/get_intern_feedback');
  const data = await res.json();
  let table = '<tr><th>Message</th><th>Status</th></tr>';
  data.forEach(row=>{
    table += `<tr><td>${row.message}</td><td><select onchange="updateIntern(${row.id}, this.value)">
      <option ${row.status=='Pending'?'selected':''}>Pending</option>
      <option ${row.status=='In Progress'?'selected':''}>In Progress</option>
      <option ${row.status=='Resolved'?'selected':''}>Resolved</option>
    </select></td></tr>`;
  });
  document.getElementById('internTable').innerHTML = table;
}

async function loadHistory(){
  const res = await fetch('/api/history');
  const data = await res.json();
  let html = '';
  data.forEach(h=>{
    html += `<div class="history-item"><div class="small"><strong>${h.action}</strong> — ${h.item_type} #${h.item_id} — ${h.admin_user || 'system'} <span class="muted">${h.timestamp}</span></div><div>${h.old_status || ''} → ${h.new_status || ''} ${h.note? '<div class="small">Note: '+h.note+'</div>':''}</div></div>`;
  });
  document.getElementById('historyList').innerHTML = html;
}

async function updateStatus(id,status){
  await fetch('/api/update_status',{method:'POST',headers:{'Content-Type':'application/json'},body: JSON.stringify({id,status,admin:'admin'})});
  await drawCharts(); await loadFeedback(); await loadHistory();
}

async function updateIntern(id,status){
  await fetch('/api/update_intern_status',{method:'POST',headers:{'Content-Type':'application/json'},body: JSON.stringify({id,status,admin:'admin'})});
  await drawCharts(); await loadIntern(); await loadHistory();
}

drawCharts(); loadFeedback(); loadIntern(); loadHistory();

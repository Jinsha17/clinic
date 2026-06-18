frappe.pages['clinic_admin'].on_page_load = function(wrapper) {
  frappe.ui.make_app_page({
    parent: wrapper,
    title: 'Clinic Admin',
    single_column: true
  });

  let script = document.createElement('script');
  script.src = 'https://cdn.jsdelivr.net/npm/vue@3/dist/vue.global.prod.js';
  script.onload = function() { initAdminApp(wrapper); };
  document.head.appendChild(script);

  let link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = 'https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css';
  document.head.appendChild(link);
}

function initAdminApp(wrapper) {
  let container = document.createElement('div');
  container.id = 'admin-app';
  container.style = 'height:calc(100vh - 60px);overflow:hidden';
  $(wrapper).find('.layout-main-section').html('').append(container);

  const { createApp, ref, onMounted } = Vue;
  createApp({
    template: `
    <div style="display:flex;height:100%;font-family:sans-serif">

      <!-- Login -->
      <div v-if="!loggedIn" style="flex:1;display:flex;align-items:center;justify-content:center;background:#f3f6fb">
        <div style="background:white;border-radius:16px;box-shadow:0 4px 24px #0002;padding:40px;width:380px;text-align:center">
          <div style="font-size:2.5rem;margin-bottom:8px">🔐</div>
          <h1 style="font-size:1.4rem;font-weight:700;color:#1e3a5f;margin-bottom:24px">Admin Access</h1>
          <div v-if="error" style="background:#fee2e2;color:#b91c1c;padding:10px;border-radius:8px;margin-bottom:16px;font-size:0.85rem">{{error}}</div>
          <input v-model="pass" type="password" placeholder="Admin Password"
            style="width:100%;padding:10px 14px;border:1px solid #e5e7eb;border-radius:8px;margin-bottom:16px;box-sizing:border-box">
          <button @click="doLogin"
            style="width:100%;padding:12px;background:#1e3a5f;color:white;border:none;border-radius:8px;cursor:pointer;font-weight:600"
            onmouseover="this.style.background='#2d5a8e'" onmouseout="this.style.background='#1e3a5f'">
            Login
          </button>
        </div>
      </div>

      <!-- Admin Dashboard -->
      <template v-if="loggedIn">
        <!-- Sidebar -->
        <div style="width:220px;background:#1e3a5f;color:white;display:flex;flex-direction:column;flex-shrink:0">
          <div style="padding:20px 16px;border-bottom:1px solid #2d5a8e">
            <div style="font-size:1.1rem;font-weight:700">🏥 Clinic Admin</div>
            <div style="font-size:0.75rem;color:#90b4d4;margin-top:4px">System Dashboard</div>
          </div>
          <nav style="flex:1;padding:12px 0">
            <div v-for="item in nav" :key="item.key" @click="active=item.key"
              :style="active===item.key ? 'padding:10px 20px;cursor:pointer;background:#2d5a8e;color:white;font-size:0.9rem' : 'padding:10px 20px;cursor:pointer;color:#90b4d4;font-size:0.9rem'">
              {{item.icon}} {{item.label}}
            </div>
          </nav>
          <div style="padding:16px">
            <button @click="loggedIn=false"
              style="width:100%;padding:8px;background:#2d5a8e;color:#90b4d4;border:none;border-radius:6px;cursor:pointer;font-size:0.85rem">
              Logout
            </button>
          </div>
        </div>

        <!-- Content -->
        <div style="flex:1;overflow-y:auto;background:#f3f6fb;padding:28px">

          <!-- Stats -->
          <div v-if="active==='stats'">
            <h1 style="font-size:1.5rem;font-weight:700;color:#1e3a5f;margin-bottom:20px">System Health</h1>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-bottom:24px">
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#3b82f6">{{stats.doctors||0}}</div>
                <div style="color:#888;margin-top:4px">Doctors</div>
              </div>
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#22c55e">{{stats.patients||0}}</div>
                <div style="color:#888;margin-top:4px">Patients</div>
              </div>
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#a855f7">{{stats.scheduled||0}}</div>
                <div style="color:#888;margin-top:4px">Scheduled</div>
              </div>
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#22c55e">{{stats.completed||0}}</div>
                <div style="color:#888;margin-top:4px">Completed</div>
              </div>
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#ef4444">{{stats.cancelled||0}}</div>
                <div style="color:#888;margin-top:4px">Cancelled</div>
              </div>
              <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;text-align:center">
                <div style="font-size:2.5rem;font-weight:700;color:#f59e0b">{{stats.available_slots||0}}</div>
                <div style="color:#888;margin-top:4px">Open Slots</div>
              </div>
            </div>
            <button @click="loadStats"
              style="padding:10px 20px;background:#1e3a5f;color:white;border:none;border-radius:8px;cursor:pointer;font-weight:600"
              onmouseover="this.style.background='#2d5a8e'" onmouseout="this.style.background='#1e3a5f'">
              🔄 Refresh Stats
            </button>
          </div>

          <!-- Lookup -->
          <div v-if="active==='lookup'">
            <h1 style="font-size:1.5rem;font-weight:700;color:#1e3a5f;margin-bottom:20px">Fix a Record</h1>
            <div style="background:white;border-radius:12px;box-shadow:0 2px 8px #0001;padding:24px;max-width:600px">
              <div style="margin-bottom:16px">
                <label style="font-size:0.85rem;color:#6b7280;display:block;margin-bottom:6px">DocType</label>
                <select v-model="lookupType" style="width:100%;padding:10px 14px;border:1px solid #e5e7eb;border-radius:8px;box-sizing:border-box">
                  <option>Clinic Appointment</option>
                  <option>Time Slot</option>
                  <option>Doctor</option>
                  <option>Patient</option>
                </select>
              </div>
              <div style="margin-bottom:16px">
                <label style="font-size:0.85rem;color:#6b7280;display:block;margin-bottom:6px">Record ID</label>
                <input v-model="lookupId" placeholder="Enter record ID..."
                  style="width:100%;padding:10px 14px;border:1px solid #e5e7eb;border-radius:8px;box-sizing:border-box">
              </div>
              <button @click="doLookup"
                style="padding:10px 24px;background:#1e3a5f;color:white;border:none;border-radius:8px;cursor:pointer;font-weight:600"
                onmouseover="this.style.background='#2d5a8e'" onmouseout="this.style.background='#1e3a5f'">
                Lookup
              </button>
              <div v-if="lookupResult" style="margin-top:20px;background:#f8fafc;border-radius:8px;padding:16px;font-size:0.8rem;font-family:monospace;white-space:pre-wrap;overflow-x:auto">{{JSON.stringify(lookupResult,null,2)}}</div>
              <div v-if="lookupError" style="margin-top:16px;background:#fee2e2;color:#b91c1c;padding:10px;border-radius:8px;font-size:0.85rem">{{lookupError}}</div>
            </div>
          </div>

        </div>
      </template>
    </div>`,
    setup() {
      const loggedIn = ref(false);
      const pass = ref('');
      const error = ref('');
      const active = ref('stats');
      const stats = ref({});
      const lookupType = ref('Clinic Appointment');
      const lookupId = ref('');
      const lookupResult = ref(null);
      const lookupError = ref('');

      const nav = [
        {key:'stats', label:'System Health', icon:'📊'},
        {key:'lookup', label:'Fix a Record', icon:'🔧'},
      ];

      const doLogin = () => {
        if(pass.value === 'admin123') {
          loggedIn.value = true;
          loadStats();
        } else {
          error.value = 'Wrong password';
        }
      };

      const loadStats = async () => {
        const r = await frappe.call({ method:'clinic_scheduler.clinic_scheduler.api.get_stats' });
        stats.value = r.message || {};
      };

      const doLookup = async () => {
        lookupResult.value = null;
        lookupError.value = '';
        if(!lookupId.value) return;
        try {
          const r = await frappe.call({ method:'frappe.client.get',
            args:{ doctype:lookupType.value, name:lookupId.value }});
          lookupResult.value = r.message;
        } catch(e) {
          lookupError.value = 'Record not found: ' + lookupId.value;
        }
      };

      return { loggedIn, pass, error, active, stats, nav, lookupType, lookupId, lookupResult, lookupError, doLogin, loadStats, doLookup };
    }
  }).mount('#admin-app');
}

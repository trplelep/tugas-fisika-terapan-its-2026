%% buat_simulink_rotasi.m
% Pembangkit Model Validasi MATLAB/Simulink (ode45) — Topik 1C: Pelambatan Flywheel
% Persamaan: I * d(omega)/dt = -(tau0 + c*omega + k*omega^2), omega >= 0
% Kelompok: Mukhamad Miftahur Rizqi Kurniawan (2042261003) & Achmad Farel (2042261136)
% Departemen Teknik Instrumentasi, Fakultas Vokasi ITS, 2026

function buat_simulink_rotasi()
    base_dir = fileparts(mfilename('fullpath'));
    if isempty(base_dir), base_dir = pwd; end
    data_dir = fullfile(base_dir, 'data');
    fig_dir  = fullfile(base_dir, 'latex', 'figures');
    if ~exist(data_dir, 'dir'), mkdir(data_dir); end
    if ~exist(fig_dir,  'dir'), mkdir(fig_dir);  end

    % Parameter acuan silinder pejal
    I      = 0.0225;
    omega0 = 100.0;
    tau0   = 0.025;
    c_visc = 8.0e-4;
    k_aero = 1.5e-5;
    t_stop_sim = 35.0;

    mdl = 'model_rotasi_flywheel';
    if bdIsLoaded(mdl), close_system(mdl, 0); end
    slx_path = fullfile(base_dir, [mdl '.slx']);
    if exist(slx_path, 'file'), delete(slx_path); end

    new_system(mdl);
    load_system(mdl);

    % Konfigurasi solver ode45 presisi tinggi
    set_param(mdl, ...
        'Solver', 'ode45', ...
        'StopTime', num2str(t_stop_sim), ...
        'RelTol', '1e-9', ...
        'AbsTol', '1e-11', ...
        'MaxStep', '0.05');

    % Tambahkan blok dengan tata letak rapi (tanpa tabrakan label)
    add_block('simulink/Sources/Constant', [mdl '/Torsi_Coulomb'], ...
        'Value', '0.025', 'Position', [70 40 130 70]);

    add_block('simulink/Math Operations/Gain', [mdl '/Redaman_Viskos'], ...
        'Gain', '8.0e-4', 'Position', [130 115 200 145]);

    add_block('simulink/Math Operations/Math Function', [mdl '/Kuadrat'], ...
        'Operator', 'square', 'Position', [70 190 115 220]);

    add_block('simulink/Math Operations/Gain', [mdl '/Drag_Udara'], ...
        'Gain', '1.5e-5', 'Position', [150 190 215 220]);

    add_block('simulink/Math Operations/Sum', [mdl '/Total_Torsi'], ...
        'Inputs', '+++', 'Position', [270 100 305 160]);

    add_block('simulink/Math Operations/Gain', [mdl '/Inv_Inersia'], ...
        'Gain', '-1/0.0225', 'Position', [355 110 435 150]);

    add_block('simulink/Continuous/Integrator', [mdl '/Integrator_Omega'], ...
        'InitialCondition', num2str(omega0), ...
        'LimitOutput', 'on', ...
        'LowerSaturationLimit', '0', ...
        'UpperSaturationLimit', 'inf', ...
        'Position', [485 112 525 148]);

    add_block('simulink/Sinks/Scope', [mdl '/Scope_Omega'], ...
        'Position', [600 45 640 80]);

    add_block('simulink/Sinks/To Workspace', [mdl '/Simpan_Omega'], ...
        'VariableName', 'sim_omega', ...
        'SaveFormat', 'Array', ...
        'Position', [585 115 675 145]);

    % Koneksi antar blok
    add_line(mdl, 'Torsi_Coulomb/1',   'Total_Torsi/1',    'autorouting', 'on');
    add_line(mdl, 'Redaman_Viskos/1',  'Total_Torsi/2',    'autorouting', 'on');
    add_line(mdl, 'Kuadrat/1',         'Drag_Udara/1',     'autorouting', 'on');
    add_line(mdl, 'Drag_Udara/1',      'Total_Torsi/3',    'autorouting', 'on');
    add_line(mdl, 'Total_Torsi/1',     'Inv_Inersia/1',    'autorouting', 'on');
    add_line(mdl, 'Inv_Inersia/1',     'Integrator_Omega/1', 'autorouting', 'on');
    add_line(mdl, 'Integrator_Omega/1','Scope_Omega/1',    'autorouting', 'on');
    add_line(mdl, 'Integrator_Omega/1','Simpan_Omega/1',   'autorouting', 'on');
    add_line(mdl, 'Integrator_Omega/1','Redaman_Viskos/1', 'autorouting', 'on');
    add_line(mdl, 'Integrator_Omega/1','Kuadrat/1',        'autorouting', 'on');

    save_system(mdl, slx_path);

    % Ekspor diagram blok Simulink resolusi tinggi
    png_path = fullfile(fig_dir, 'simulink_rotasi.png');
    print(['-s' mdl], '-dpng', '-r300', png_path);

    % Jalankan simulasi ode45
    simOut = sim(mdl, 'ReturnWorkspaceOutputs', 'on');
    t_sim = simOut.tout;
    w_sim = simOut.sim_omega;

    % Simpan titik sampel bersih (interval 1.0 s) & kurva rapat untuk Gnuplot
    t_grid = (0:1.0:35.0)';
    w_grid = interp1(t_sim, w_sim, t_grid, 'pchip');
    w_grid(w_grid < 0) = 0;

    % Hitung galat terhadap solusi analitik eksak arctan
    delta = 4*k_aero*tau0 - c_visc^2;
    sq = sqrt(delta);
    C0 = atan((2*k_aero*omega0 + c_visc) / sq);
    t_stop_ex = (2*I / sq) * (C0 - atan(c_visc / sq));
    w_ex = zeros(size(t_grid));
    for idx = 1:numel(t_grid)
        if t_grid(idx) < t_stop_ex
            w_ex(idx) = max(0, (sq * tan(C0 - (sq/(2*I))*t_grid(idx)) - c_visc) / (2*k_aero));
        end
    end
    mask = w_ex > 0.5;
    max_rel_pct = max(abs(w_grid(mask) - w_ex(mask)) ./ w_ex(mask)) * 100.0;

    dat_path = fullfile(data_dir, 'rotasi_simulink_ode45.dat');
    fid = fopen(dat_path, 'w');
    fprintf(fid, '# Validasi Silang MATLAB/Simulink (ode45) — Flywheel Silinder Pejal\n');
    fprintf(fid, '# Galat Relatif Maks Simulink vs Analitik Eksak (arctan): %.4e%%\n', max_rel_pct);
    fprintf(fid, '# t(s)  omega_simulink(rad/s)  omega_eksak(rad/s)\n');
    for idx = 1:numel(t_grid)
        fprintf(fid, '%8.3f %14.6f %14.6f\n', t_grid(idx), w_grid(idx), w_ex(idx));
    end
    fclose(fid);

    fprintf('[SIMULINK ROTASI OK] SLX=%s | PNG=%s | MaxRelErr=%.4e%%\n', slx_path, png_path, max_rel_pct);
    close_system(mdl, 0);
end

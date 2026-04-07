% Generate CDM parameter study plots (Figs. 1c, 11a, 11b).
%
% Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.
%
% Outputs:
%   results/fig1c_p1_effect.png
%   results/fig11a_Yin_effect.png
%   results/fig11b_p2_effect.png
%
% Run from MATLAB with:
%   cd('<repo>/code'); plot_cdm_matlab

clear; clc;

% ---------------------------------------------------------------------------
% Settings
% ---------------------------------------------------------------------------
EPSILON_MAX = 0.001;   % Paper axis: 0 to 1e-3
N_STEPS     = 1000;

% Results directory (relative to this script's location)
script_dir  = fileparts(mfilename('fullpath'));
results_dir = fullfile(script_dir, '..', 'results');
if ~exist(results_dir, 'dir')
    mkdir(results_dir);
end

% ---------------------------------------------------------------------------
% Plot 1 — Fig. 1(c): Effect of p1
% ---------------------------------------------------------------------------
E    = 2.5e9;
Y_in = 300.0;   % J/m^3 — paper caption: E=2.5 GPa, Yin=300 J/m^3, p2=1
p2   = 1.0;
p1_values = [0.5, 1.0, 2.0, 5.0, 10.0];

fprintf('\n=== Parameter Log: Fig 1(c) ===\n');
fprintf('%-6s | %-8s | %-12s | %-6s | %-6s\n', 'Curve', 'E (GPa)', 'Y_in (J/m3)', 'p1', 'p2');
fprintf('%s\n', repmat('-', 1, 49));
for idx = 1:length(p1_values)
    fprintf('  %-4d | %-8.1f | %-12.0f | %-6.1f | %-6.1f\n', ...
        idx, E/1e9, Y_in, p1_values(idx), p2);
end

fig1 = figure('Position', [100, 100, 800, 600]);
hold on; grid on;
colors = lines(length(p1_values));

for k = 1:length(p1_values)
    p1    = p1_values(k);
    model = ContinuumDamageModel(E, Y_in, p1, p2);
    [strain, stress, ~] = model.run_uniaxial(EPSILON_MAX, N_STEPS, true);
    plot(strain, stress / 1e6, 'Color', colors(k,:), ...
         'DisplayName', sprintf('p_1 = %.1f', p1));
end

xlabel('Strain');
ylabel('Stress (MPa)');
title('Effect of p_1 on CDM Stress Response (Fig. 1c)');
legend('show');
hold off;

out_path = fullfile(results_dir, 'fig1c_p1_effect.png');
exportgraphics(fig1, out_path, 'Resolution', 300);
fprintf('  Saved: %s\n', out_path);
close(fig1);

% ---------------------------------------------------------------------------
% Plot 2 — Fig. 11(a): Effect of Y_in
% ---------------------------------------------------------------------------
E           = 2.5e9;
p1          = 1.0;
p2          = 1.0;
Y_in_values = [100.0, 200.0, 300.0, 400.0, 500.0];   % J/m^3 — from paper Fig 11(a)

fprintf('\n=== Parameter Log: Fig 11(a) ===\n');
fprintf('%-6s | %-8s | %-12s | %-6s | %-6s\n', 'Curve', 'E (GPa)', 'Y_in (J/m3)', 'p1', 'p2');
fprintf('%s\n', repmat('-', 1, 49));
for idx = 1:length(Y_in_values)
    fprintf('  %-4d | %-8.1f | %-12.0f | %-6.1f | %-6.1f\n', ...
        idx, E/1e9, Y_in_values(idx), p1, p2);
end

fig2 = figure('Position', [100, 100, 800, 600]);
hold on; grid on;
colors = lines(length(Y_in_values));

strain_results = cell(length(Y_in_values), 1);
damage_results = cell(length(Y_in_values), 1);

for k = 1:length(Y_in_values)
    Yin_k = Y_in_values(k);
    model = ContinuumDamageModel(E, Yin_k, p1, p2);
    [strain, stress, damage] = model.run_uniaxial(EPSILON_MAX, N_STEPS, true);
    plot(strain, stress / 1e6, 'Color', colors(k,:), ...
         'DisplayName', sprintf('Y_{in} = %.0f J/m^3', Yin_k));
    strain_results{k} = strain;
    damage_results{k} = damage;
end

xlabel('Strain');
ylabel('Stress (MPa)');
title('Effect of Y_{in} on CDM Stress Response (Fig. 11a)');
legend('show');
hold off;

out_path = fullfile(results_dir, 'fig11a_Yin_effect.png');
exportgraphics(fig2, out_path, 'Resolution', 300);
fprintf('  Saved: %s\n', out_path);
close(fig2);

% Quantitative validation
fprintf('\n=== Quantitative Validation: Y_in Study ===\n');
fprintf('%-16s | %-20s | %-22s | %s\n', ...
    'Y_in', 'eps_in (analytical)', 'eps_onset (simulated)', 'Match?');
fprintf('%s\n', repmat('-', 1, 76));

tol = 2.0 * EPSILON_MAX / N_STEPS;   % two strain-step tolerance

for k = 1:length(Y_in_values)
    Yin_k             = Y_in_values(k);
    eps_in_analytical = sqrt(2.0 * Yin_k / E);
    strain_arr        = strain_results{k};
    damage_arr        = damage_results{k};
    onset_idx         = find(damage_arr > 0.0, 1, 'first');
    if isempty(onset_idx)
        eps_onset_str = 'N/A (beyond range)';
        match_str     = 'N/A';
    else
        eps_onset_sim = strain_arr(onset_idx);
        eps_onset_str = sprintf('%.6f', eps_onset_sim);
        if abs(eps_onset_sim - eps_in_analytical) <= tol
            match_str = 'YES';
        else
            match_str = 'NO';
        end
    end
    fprintf('%-12.1f J/m3  | %-20.6f | %-22s | %s\n', ...
        Yin_k, eps_in_analytical, eps_onset_str, match_str);
end

% ---------------------------------------------------------------------------
% Plot 3 — Fig. 11(b): Effect of p2
% ---------------------------------------------------------------------------
E         = 2.5e9;
Y_in      = 300.0;   % J/m^3 — same as Fig 1(c); onset at eps=4.9e-4
p1        = 1.0;
p2_values = [0.5, 1.0, 2.0, 3.0, 5.0];

fprintf('\n=== Parameter Log: Fig 11(b) ===\n');
fprintf('%-6s | %-8s | %-12s | %-6s | %-6s\n', 'Curve', 'E (GPa)', 'Y_in (J/m3)', 'p1', 'p2');
fprintf('%s\n', repmat('-', 1, 49));
for idx = 1:length(p2_values)
    fprintf('  %-4d | %-8.1f | %-12.0f | %-6.1f | %-6.1f\n', ...
        idx, E/1e9, Y_in, p1, p2_values(idx));
end

fig3 = figure('Position', [100, 100, 800, 600]);
hold on; grid on;
colors = lines(length(p2_values));

for k = 1:length(p2_values)
    p2    = p2_values(k);
    model = ContinuumDamageModel(E, Y_in, p1, p2);
    [strain, stress, ~] = model.run_uniaxial(EPSILON_MAX, N_STEPS, true);
    plot(strain, stress / 1e6, 'Color', colors(k,:), ...
         'DisplayName', sprintf('p_2 = %.1f', p2));
end

xlabel('Strain');
ylabel('Stress (MPa)');
title('Effect of p_2 on CDM Stress Response (Fig. 11b)');
legend('show');
hold off;

out_path = fullfile(results_dir, 'fig11b_p2_effect.png');
exportgraphics(fig3, out_path, 'Resolution', 300);
fprintf('  Saved: %s\n', out_path);
close(fig3);

fprintf('\nAll plots saved to results/\n');

classdef ContinuumDamageModel
% Simo-Ju Continuum Damage Model (CDM) with Weibull damage function.
%
% Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.
%
% ASSUMPTION: Uniaxial stress with free lateral contraction (NOT uniaxial strain).
%   sigma   = (1 - omega) * E * epsilon        (Eq. 21)
%   psi_0   = 0.5 * E * epsilon^2              (strain energy density)
%
% Poisson's ratio does not enter this 1D reduction.

    properties
        E       % Young's modulus (Pa)
        Y_in    % Damage initiation threshold (J/m^3)
        p1      % Failure rate parameter (dimensionless, > 0)
        p2      % Shape parameter (dimensionless, > 0)
        mu_visc % Viscous regularisation coefficient (1/s)
    end

    methods

        function obj = ContinuumDamageModel(E, Y_in, p1, p2, mu_visc)
            % ContinuumDamageModel  Construct a CDM model instance.
            %
            % Inputs:
            %   E       - Young's modulus (Pa), e.g. 2.5e9
            %   Y_in    - Damage initiation threshold (J/m^3), e.g. 300.0
            %   p1      - Failure rate parameter (dimensionless, > 0)
            %   p2      - Shape parameter (dimensionless, > 0)
            %   mu_visc - Viscous regularisation coeff (1/s), default 20.0
            if nargin < 5
                mu_visc = 20.0;
            end
            obj.E       = E;
            obj.Y_in    = Y_in;
            obj.p1      = p1;
            obj.p2      = p2;
            obj.mu_visc = mu_visc;
        end

        function psi0 = elastic_strain_energy(obj, epsilon)
            % elastic_strain_energy  Return elastic strain energy density (J/m^3).
            %
            % psi_0 = 0.5 * E * epsilon^2
            %
            % Input:
            %   epsilon - Engineering strain (dimensionless)
            %
            % Output:
            %   psi0    - Strain energy density (J/m^3)
            psi0 = 0.5 * obj.E * epsilon^2;
        end

        function G = weibull_damage(obj, psi0)
            % weibull_damage  Return Weibull damage variable G(psi_0) in [0, 1].
            %
            % Implements Eq. 23 from Brandyberry et al. (2022):
            %   G = 1 - exp( -((psi_0 - Y_in) / (p1 * Y_in))^p2 )
            %
            % Guard: returns 0.0 when psi_0 <= Y_in (no damage initiated).
            %
            % Input:
            %   psi0 - Elastic strain energy density (J/m^3)
            %
            % Output:
            %   G    - Damage variable in [0, 1]
            if psi0 <= obj.Y_in
                G = 0.0;
                return;
            end
            arg = (psi0 - obj.Y_in) / (obj.p1 * obj.Y_in);
            G   = 1.0 - exp(-(arg ^ obj.p2));
            G   = max(0.0, min(1.0, G));
        end

        function omega_n = update_damage(obj, psi0, omega_prev, dt)
            % update_damage  Return updated damage with viscous regularisation (Eq. 24).
            %
            % Canonical viscous update:
            %   if G_val >= omega_prev:
            %       omega_n = (omega_prev + mu_visc * dt * G_val) / (1 + mu_visc * dt)
            %   else:
            %       omega_n = omega_prev
            %
            % dt is explicit — never hard-coded.
            %
            % Inputs:
            %   psi0       - Current elastic strain energy density (J/m^3)
            %   omega_prev - Damage variable at previous step (in [0, 1])
            %   dt         - Time step (s)
            %
            % Output:
            %   omega_n    - Updated damage variable in [0, 1]
            G_val = obj.weibull_damage(psi0);
            g = G_val - omega_prev;
            if g >= 0.0
                omega_n = (omega_prev + obj.mu_visc * dt * G_val) / (1.0 + obj.mu_visc * dt);
            else
                omega_n = omega_prev;
            end
            omega_n = max(0.0, min(1.0, omega_n));
        end

        function omega_n = update_damage_rate_independent(obj, psi0, omega_prev)
            % update_damage_rate_independent  Return damage using rate-independent envelope.
            %
            % omega_n = max(omega_prev, G(psi_0))
            %
            % USE ONLY for static parameter study plots — this method ignores
            % viscous regularisation and represents the quasi-static, rate-
            % independent upper bound of the damage evolution.
            %
            % Inputs:
            %   psi0       - Current elastic strain energy density (J/m^3)
            %   omega_prev - Damage variable at previous step (in [0, 1])
            %
            % Output:
            %   omega_n    - Updated damage variable in [0, 1]
            G_val   = obj.weibull_damage(psi0);
            omega_n = max(omega_prev, G_val);
            omega_n = max(0.0, min(1.0, omega_n));
        end

        function sigma = compute_stress(obj, epsilon, omega)
            % compute_stress  Return effective stress (Pa) under damage (Eq. 21).
            %
            % sigma = (1 - omega) * E * epsilon
            %
            % Inputs:
            %   epsilon - Engineering strain (dimensionless)
            %   omega   - Damage variable in [0, 1]
            %
            % Output:
            %   sigma   - Cauchy stress (Pa)
            sigma = (1.0 - omega) * obj.E * epsilon;
        end

        function [strain_arr, stress_arr, damage_arr] = run_uniaxial(obj, epsilon_max, n_steps, rate_independent)
            % run_uniaxial  Run a uniaxial loading simulation.
            %
            % Monotonically increases strain from 0 to epsilon_max over n_steps.
            %
            % Inputs:
            %   epsilon_max      - Maximum engineering strain
            %   n_steps          - Number of strain increments
            %   rate_independent - If true (default), use update_damage_rate_independent.
            %                      If false, use update_damage with dt = epsilon_max/n_steps.
            %
            % Outputs:
            %   strain_arr  - 1 x n_steps row vector of strains
            %   stress_arr  - 1 x n_steps row vector of stresses (Pa)
            %   damage_arr  - 1 x n_steps row vector of damage values
            if nargin < 4
                rate_independent = true;
            end

            strain_arr = linspace(0.0, epsilon_max, n_steps);
            stress_arr = zeros(1, n_steps);
            damage_arr = zeros(1, n_steps);

            omega = 0.0;
            dt    = epsilon_max / n_steps;  % pseudo-time step (used only when rate_independent=false)

            for i = 1:n_steps
                eps  = strain_arr(i);
                psi0 = obj.elastic_strain_energy(eps);
                if rate_independent
                    omega = obj.update_damage_rate_independent(psi0, omega);
                else
                    omega = obj.update_damage(psi0, omega, dt);
                end
                stress_arr(i) = obj.compute_stress(eps, omega);
                damage_arr(i) = omega;
            end
        end

    end % methods
end % classdef

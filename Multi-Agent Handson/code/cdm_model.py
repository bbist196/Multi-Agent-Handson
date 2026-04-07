"""Simo-Ju Continuum Damage Model (CDM) — core module.

Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

ASSUMPTION: Uniaxial stress with free lateral contraction (NOT uniaxial strain).
    sigma   = (1 - omega) * E * epsilon        (Eq. 21)
    psi_0   = 0.5 * E * epsilon**2             (strain energy density)

Poisson's ratio does not enter this 1D reduction.
"""

import numpy as np


class ContinuumDamageModel:
    """Simo-Ju Continuum Damage Model (CDM) with Weibull damage function.

    Reference: Brandyberry, Zhang & Geubelle (2022), CMAE 399, 115388.

    ASSUMPTION: Uniaxial stress with free lateral contraction.
    sigma = (1 - omega) * E * epsilon
    psi_0 = 0.5 * E * epsilon**2
    Poisson's ratio does not enter this 1D reduction.
    """

    def __init__(self, E, Y_in, p1, p2, mu_visc=20.0):
        """Initialise the CDM model.

        Parameters
        ----------
        E : float
            Young's modulus (Pa). Example: 2.5e9
        Y_in : float
            Damage initiation threshold (J/m³). Example: 300.0
        p1 : float
            Failure rate parameter (dimensionless, > 0).
        p2 : float
            Shape parameter (dimensionless, > 0).
        mu_visc : float, optional
            Viscous regularisation coefficient (s⁻¹). Default: 20.0.
        """
        self.E = E
        self.Y_in = Y_in
        self.p1 = p1
        self.p2 = p2
        self.mu_visc = mu_visc

    # ------------------------------------------------------------------
    # Core constitutive methods
    # ------------------------------------------------------------------

    def elastic_strain_energy(self, epsilon):
        """Return elastic strain energy density (J/m³).

        psi_0 = 0.5 * E * epsilon**2

        Parameters
        ----------
        epsilon : float
            Engineering strain (dimensionless).

        Returns
        -------
        float
            Strain energy density in J/m³.
        """
        return 0.5 * self.E * epsilon ** 2

    def weibull_damage(self, psi0):
        """Return Weibull damage variable G(psi_0) in [0, 1].

        Implements Eq. 23 from Brandyberry et al. (2022):
            G = 1 - exp( -((psi_0 - Y_in) / (p1 * Y_in)) ** p2 )

        Guard: returns 0.0 when psi_0 <= Y_in (no damage initiated).

        Parameters
        ----------
        psi0 : float
            Elastic strain energy density (J/m³).

        Returns
        -------
        float
            Damage variable in [0, 1].
        """
        if psi0 <= self.Y_in:
            return 0.0
        arg = (psi0 - self.Y_in) / (self.p1 * self.Y_in)
        G = 1.0 - np.exp(-(arg ** self.p2))
        return float(np.clip(G, 0.0, 1.0))

    def update_damage(self, psi0, omega_prev, dt):
        """Return updated damage with viscous regularisation (Eq. 24).

        Canonical viscous update:
            if G_val >= omega_prev:
                omega_n = (omega_prev + mu_visc * dt * G_val) / (1 + mu_visc * dt)
            else:
                omega_n = omega_prev

        Parameters
        ----------
        psi0 : float
            Current elastic strain energy density (J/m³).
        omega_prev : float
            Damage variable at previous step (dimensionless, in [0, 1]).
        dt : float
            Time step (s). Must be passed explicitly — never hard-coded.

        Returns
        -------
        float
            Updated damage variable in [0, 1].
        """
        G_val = self.weibull_damage(psi0)
        g = G_val - omega_prev
        if g >= 0.0:
            omega_n = (omega_prev + self.mu_visc * dt * G_val) / (1.0 + self.mu_visc * dt)
        else:
            omega_n = omega_prev
        return float(np.clip(omega_n, 0.0, 1.0))

    def update_damage_rate_independent(self, psi0, omega_prev):
        """Return updated damage using rate-independent envelope.

        omega_n = max(omega_prev, G(psi_0))

        USE ONLY for static parameter study plots — this method ignores
        viscous regularisation and represents the quasi-static, rate-
        independent upper bound of the damage evolution.

        Parameters
        ----------
        psi0 : float
            Current elastic strain energy density (J/m³).
        omega_prev : float
            Damage variable at previous step (dimensionless, in [0, 1]).

        Returns
        -------
        float
            Updated damage variable in [0, 1].
        """
        G_val = self.weibull_damage(psi0)
        omega_n = max(omega_prev, G_val)
        return float(np.clip(omega_n, 0.0, 1.0))

    def compute_stress(self, epsilon, omega):
        """Return effective stress (Pa) under damage (Eq. 21).

        sigma = (1 - omega) * E * epsilon

        Parameters
        ----------
        epsilon : float
            Engineering strain (dimensionless).
        omega : float
            Damage variable in [0, 1].

        Returns
        -------
        float
            Cauchy stress in Pa.
        """
        return (1.0 - omega) * self.E * epsilon

    # ------------------------------------------------------------------
    # Simulation driver
    # ------------------------------------------------------------------

    def run_uniaxial(self, epsilon_max, n_steps, rate_independent=True):
        """Run a uniaxial loading simulation.

        Monotonically increases strain from 0 to epsilon_max over n_steps.

        Parameters
        ----------
        epsilon_max : float
            Maximum engineering strain.
        n_steps : int
            Number of strain increments.
        rate_independent : bool, optional
            If True (default), use ``update_damage_rate_independent``.
            If False, use ``update_damage`` with dt = epsilon_max / n_steps
            as pseudo-time step.

        Returns
        -------
        strain_array : np.ndarray, shape (n_steps,)
        stress_array : np.ndarray, shape (n_steps,)
        damage_array : np.ndarray, shape (n_steps,)
        """
        strain_array = np.linspace(0.0, epsilon_max, n_steps)
        stress_array = np.zeros(n_steps)
        damage_array = np.zeros(n_steps)

        omega = 0.0
        dt = epsilon_max / n_steps  # pseudo-time step (used only when rate_independent=False)

        for i, eps in enumerate(strain_array):
            psi0 = self.elastic_strain_energy(eps)
            if rate_independent:
                omega = self.update_damage_rate_independent(psi0, omega)
            else:
                omega = self.update_damage(psi0, omega, dt=dt)
            stress_array[i] = self.compute_stress(eps, omega)
            damage_array[i] = omega

        return strain_array, stress_array, damage_array

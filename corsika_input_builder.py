"""
corsika_input_builder.py
Generador de tarjetas de entrada CORSIKA 7 en Python puro.
Sin dependencias de GUI/tkinter; importable en cualquier entorno Python.
"""
import random as _random

REQUIRED_KEYWORDS = [
    "RUNNR", "NSHOW", "PRMPAR", "ESLOPE", "ERANGE",
    "THETAP", "PHIP", "SEED", "OBSLEV", "MAGNET",
    "HADFLG", "ECUTS", "EXIT",
]


def build_corsika_input_card(particle_code_str, energy_gev_str,
                              seed1=None, seed2=None,
                              direct_output_path="./RUNS/",
                              zenith_deg=0.0, n_showers=1, obslev_m=0.0,
                              magnet_bx=20.0, magnet_bz=42.8,
                              ecuts_had=1.0, ecuts_mu=1.0, ecuts_em=0.001,
                              radnkg_m=200, use_egs=False):
    """
    Return a CORSIKA 7 steering card as a string.

    particle_code_str  : CORSIKA particle code (e.g. '14' for proton).
    energy_gev_str     : Energy in GeV in CORSIKA format (e.g. '5.0E+05').
    seed1, seed2       : Optional RNG seeds; random if None.
    direct_output_path : Directory where CORSIKA writes DAT files (must end with /).
    zenith_deg         : Fixed zenith angle in degrees (0 = vertical).
    n_showers          : Number of showers to simulate.
    obslev_m           : Observation level altitude in metres above sea level.

    CORSIKA must be compiled with --enable-CERENKOV for the Cherenkov column
    in the .long file to be populated (see README.md : CORSIKA compilation).
    No extra input cards are required; the .long column is filled automatically.
    """
    s1 = seed1 if seed1 is not None else _random.randint(1, 900_000_000)
    s2 = seed2 if seed2 is not None else _random.randint(1, 900_000_000)
    obslev_cm = obslev_m * 100.0
    return (
        f"RUNNR   1                             run number\n"
        f"NSHOW   {n_showers}                             number of showers to generate\n"
        f"PRMPAR  {particle_code_str}                            prim. particle (1=gamma, 14=proton, ...)\n"
        f"ESLOPE  -2.7                          slope of primary energy spectrum\n"
        f"ERANGE  {energy_gev_str}  {energy_gev_str} energy range of primary particle (GeV)\n"
        f"THETAP  {zenith_deg:.1f}  {zenith_deg:.1f}                range of zenith angle (degree)\n"
        f"PHIP    -180.  180.                   range of azimuth angle (degree)\n"
        f"SEED    {s1}   0   0                     seed for 1. random number sequence\n"
        f"SEED    {s2}   0   0                     seed for 2. random number sequence\n"
        f"*THIN    1.E-2  1.E2  0.               thinning definition\n"
        f"*THINH   10.  10.                      relative threshold and weight for hadron thinning\n"
        f"OBSLEV  {obslev_cm:.0f}.                            observation level (in cm)\n"
        f"MAGNET  {magnet_bx:.1f}  {magnet_bz:.1f}                   magnetic field (µT: Bx horiz-N, Bz vert-down)\n"
        f"HADFLG  0  0  0  0  0  2              flags hadr.interact.&fragmentation\n"
        f"ECUTS   {ecuts_had:.3f}  {ecuts_mu:.3f}  {ecuts_em:.4f}  {ecuts_em:.4f}  energy cuts (GeV): hadrons, muons, EM\n"
        f"PLOTSH  T\n"
        f"MUADDI  T                             additional info for muons\n"
        f"MUMULT  T                             muon multiple scattering angle\n"
        f"ELMFLG  T   {'T' if use_egs else 'F'}                         em. interaction flags (NKG,EGS)\n"
        f"RADNKG  {radnkg_m * 100:.0f}.                        outer radius for NKG lat.dens.distr. (cm)\n"
        f"CERFIL  0                             suppress individual Cherenkov photon output file\n"
        f"EPOPAR input ../epos/epos.param        !initialization input file for epos\n"
        f"EPOPAR fname inics ../epos/epos.inics  !initialization input file for epos\n"
        f"EPOPAR fname iniev ../epos/epos.iniev  !initialization input file for epos\n"
        f"EPOPAR fname initl ../epos/epos.initl  !initialization input file for epos\n"
        f"EPOPAR fname inirj ../epos/epos.inirj  !initialization input file for epos\n"
        f"EPOPAR fname inihy ../epos/epos.ini1b  !initialization input file for epos\n"
        f"EPOPAR fname check none                !dummy output file for epos\n"
        f"EPOPAR fname histo none                !dummy output file for epos\n"
        f"EPOPAR fname data  none                !dummy output file for epos\n"
        f"EPOPAR fname copy  none                !dummy output file for epos\n"
        f"LONGI   T  10.  F  T                  longit.distr. & step size & fit & outfile\n"
        f"ECTMAP  1.E11                          cut on gamma factor for printout\n"
        f"MAXPRT  1                             max. number of printed events\n"
        f"DIRECT  {direct_output_path}                       output directory\n"
        f"USER    you                           user \n"
        f"*PAROUT F F                            suppress DAT file\n"
        f"DEBUG   F  6  F  1000000              debug flag and log.unit for out\n"
        f"EXIT                                  terminates input"
    )

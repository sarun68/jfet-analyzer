"""Command-line entry point. Run from the project root: python -m src.cli."""

import argparse
import sys

from .jfet_model import curve_samples, transfer_current


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description='N-channel JFET DC Analyzer (mA, kOhm, V)')
    commands = parser.add_subparsers(dest='command', required=True)
    transfer = commands.add_parser('transfer', help='Transfer current and/or PNG curve')
    transfer.add_argument('--idss-ma', type=float, required=True)
    transfer.add_argument('--vp-v', type=float, required=True)
    transfer.add_argument('--vgs-v', type=float)
    transfer.add_argument('--points', type=int, default=201)
    transfer.add_argument('--output', help='PNG destination')
    bias = commands.add_parser('self-bias', help='Physical-root Q-point and saturation check')
    bias.add_argument('--idss-ma', type=float, required=True)
    bias.add_argument('--vp-v', type=float, required=True)
    bias.add_argument('--vdd-v', type=float, required=True)
    bias.add_argument('--rd-kohm', type=float, required=True)
    bias.add_argument('--rs-kohm', type=float, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == 'self-bias':
            from .self_bias import solve_self_bias
            result = solve_self_bias(args.idss_ma, args.vp_v, args.vdd_v,
                                     args.rd_kohm, args.rs_kohm)
            valid = result['model_applicable']
            print('Q-point' if valid else 'Candidate / NOT a verified Q-point')
            print(f"ID = {result['id_ma']:.6f} mA")
            print(f"VGS = {result['vgs_v']:.6f} V")
            print(f"VDS = {result['vds_v']:.6f} V")
            print(f"Saturation threshold (VGS - VP) = {result['saturation_threshold_v']:.6f} V")
            print(f"Status: {result['status']}")
            if not valid:
                print(result['warning'])
            return 0 if valid else 1
        voltages, currents = curve_samples(args.idss_ma, args.vp_v, args.points)
        current = None
        if args.vgs_v is not None:
            current = transfer_current(args.idss_ma, args.vp_v, args.vgs_v)
        output = args.output
        if output is None and args.vgs_v is None:
            output = 'outputs/transfer_curve.png'
        if output is not None:
            from .plotting import save_transfer_plot
            save_transfer_plot(voltages, currents, output)
        if current is not None:
            print(f'VGS = {args.vgs_v:.6f} V; ID = {current:.6f} mA')
        if output is not None:
            print(f'Curve saved: {output} (ideal saturation model)')
        return 0
    except (ValueError, OSError, ArithmeticError, ImportError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())

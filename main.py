import argparse
import json
import logging
import random
import sys
from fractions import Fraction
from pathlib import Path

from config_manager import ConfigManager
from experiments import run_alpha_sweep_experiment, run_adaptive_hybrid_experiment

logger = logging.getLogger(__name__)


def read_requests(stream):
    """Yield an item as soon as whitespace terminates it, or at EOF."""
    item = None
    line = 1
    while char := stream.read(1):
        if char.isspace():
            if item is not None:
                yield item
                item = None
            if char == "\n":
                line += 1
        elif item is None and char in ("1", "2"):
            item = int(char)
        else:
            raise ValueError(f"line {line}: expected a whitespace-separated item ID of 1 or 2")
    if item is not None:
        yield item


def run_online(argv: list[str]) -> None:
    from shared_threshold import SharedThresholdPolicy

    parser = argparse.ArgumentParser(
        prog="main.py online",
        description="Serve requests from stdin. Enter item IDs 1 or 2 separated by whitespace.",
    )
    parser.add_argument("--prices", type=int, nargs=3, required=True, metavar=("B1", "B2", "BUNDLE"))
    sampling = parser.add_mutually_exclusive_group()
    sampling.add_argument("--seed", type=int, help="Replay one draw of the randomized policy.")
    sampling.add_argument("--deterministic", action="store_true", help="Use threshold 1.")
    parser.add_argument("--trace", action="store_true", help="Emit a JSON decision after each request.")
    args = parser.parse_args(argv)
    try:
        if args.deterministic:
            policy = SharedThresholdPolicy(*args.prices)
        else:
            policy = SharedThresholdPolicy.randomized(*args.prices, rng=random.Random(args.seed))
    except ValueError as error:
        parser.error(str(error))

    counts = [0, 0]
    try:
        for item in read_requests(sys.stdin):
            action = policy.step(item)
            counts[item - 1] += 1
            if args.trace:
                print(json.dumps({"item": item, "action": action, "cost": policy.cost}), flush=True)
    except ValueError as error:
        parser.error(str(error))

    b1, b2, bundle = args.prices
    optimum = min(bundle, min(counts[0], b1) + min(counts[1], b2))
    print(json.dumps({
        "threshold": str(policy.threshold),
        "request_counts": counts,
        "cost": policy.cost,
        "offline_optimum": optimum,
        "realized_ratio": str(Fraction(policy.cost, optimum)) if optimum else None,
    }))


def main() -> None:
    """
    Main entry point for running ski rental problem experiments.
    
    Provides a command-line interface for executing different experimental scenarios
    with comprehensive error handling and logging.
    
    Raises:
        SystemExit: On argument parsing errors or critical failures
    """
    if sys.argv[1:2] == ["online"]:
        run_online(sys.argv[2:])
        return

    parser = argparse.ArgumentParser(
        description="Run ski rental problem experiments with comprehensive scenario support.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  %(prog)s online --help
  %(prog)s --experiment AdversarialScenario
  %(prog)s --experiment AdaptiveHybridExperiment --scenario IndependentPurchaseScenario
  %(prog)s --experiment AdversarialScenario --config custom_config.ini
        """
    )
    
    parser.add_argument(
        '--experiment',
        type=str,
        required=True,
        choices=['AdversarialScenario', 'IndependentPurchaseScenario', 'AdaptiveHybridExperiment'],
        help='The name of the experiment scenario to run.'
    )
    
    parser.add_argument(
        '--scenario',
        type=str,
        help='The specific scenario (e.g., AdversarialScenario, IndependentPurchaseScenario) for AdaptiveHybridExperiment.'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config.ini',
        help='Configuration file path (default: config.ini)'
    )
    parser.add_argument(
        '--seed',
        type=int,
        help='Random seed for replaying the experiment.'
    )
    parser.add_argument(
        '--output-dir',
        type=Path,
        default=Path('logs'),
        help='Directory for Markdown reports (default: logs). Use a new directory to keep earlier runs.'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging output'
    )
    
    args = parser.parse_args()

    # Configure logging level based on verbose flag
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose logging enabled")
    
    logger.info(f"Starting ski rental experiment: {args.experiment}")
    logger.info(f"Configuration file: {args.config}")
    
    try:
        # Validate configuration file exists
        config_path = Path(args.config)
        if not config_path.exists():
            logger.error(f"Configuration file not found: {args.config}")
            sys.exit(1)
            
        # Initialize configuration manager with error handling
        config_manager = ConfigManager(args.config)
        logger.info("Configuration loaded successfully")
        
        # Execute experiment based on type
        if args.experiment == 'AdaptiveHybridExperiment':
            if not args.scenario:
                logger.error("--scenario is required for AdaptiveHybridExperiment")
                parser.print_help()
                sys.exit(1)
                
            logger.info(f"Running adaptive hybrid experiment with scenario: {args.scenario}")
            params = config_manager.get_scenario_parameters(args.scenario)
            run_adaptive_hybrid_experiment(
                params, args.scenario, seed=args.seed, output_dir=args.output_dir
            )
            
        elif args.experiment in ['AdversarialScenario', 'IndependentPurchaseScenario']:
            logger.info(f"Running alpha sweep experiment: {args.experiment}")
            params = config_manager.get_scenario_parameters(args.experiment)
            run_alpha_sweep_experiment(
                params, args.experiment, seed=args.seed, output_dir=args.output_dir
            )
            
        else:
            logger.error(f"Unknown experiment type: {args.experiment}")
            sys.exit(1)
            
        logger.info("Experiment completed successfully")
        
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except OSError as e:
        logger.error(f"Output error: {e}")
        sys.exit(1)
        
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
        
    except RuntimeError as e:
        logger.error(f"Runtime error during experiment: {e}")
        sys.exit(1)
        
    except KeyboardInterrupt:
        logger.warning("Experiment interrupted by user")
        sys.exit(130)  # Standard exit code for SIGINT
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()

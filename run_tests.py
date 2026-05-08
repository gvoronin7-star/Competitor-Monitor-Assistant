"""
Скрипт для удобного запуска тестов
"""
import subprocess
import sys
import argparse


def run_tests(args=None):
    """Запуск тестов с параметрами"""
    parser = argparse.ArgumentParser(description="Запуск тестов Competitor Monitor")
    parser.add_argument("--coverage", action="store_true", help="Включить отчёт о покрытии")
    parser.add_argument("--verbose", "-v", action="store_true", help="Подробный вывод")
    parser.add_argument("--html", action="store_true", help="Сгенерировать HTML отчёт")
    parser.add_argument("--fail-under", type=int, default=70, help="Минимальное покрытие для успеха")
    parser.add_argument("test_file", nargs="?", help="Конкретный файл для тестирования")
    
    parsed_args = parser.parse_args(args)
    
    cmd = [sys.executable, "-m", "pytest", "tests/"]
    
    if parsed_args.verbose:
        cmd.append("-v")
    
    if parsed_args.coverage or parsed_args.html:
        cmd.extend(["--cov=backend", f"--cov-fail-under={parsed_args.fail_under}"])
        
        if parsed_args.html:
            cmd.extend(["--cov-report=html"])
        else:
            cmd.extend(["--cov-report=term-missing"])
    
    if parsed_args.test_file:
        cmd.append(parsed_args.test_file)
    
    print(f"Запуск: {' '.join(cmd)}")
    print("=" * 60)
    
    result = subprocess.run(cmd)
    
    if parsed_args.html:
        print("\nHTML отчёт сгенерирован в: htmlcov/index.html")
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())

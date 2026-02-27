from arc.dependency_graph import DependencyGraph
from arc.dependency_analyzer import DependencyAnalyzer
from arc.visualizer import DependencyVisualizer


def example_real_project():
    """
    Пример реального проекта - веб-приложение
    """
    print("\n" + "="*70)
    print("ПРИМЕР: АНАЛИЗ ЗАВИСИМОСТЕЙ ВЕБ-ПРИЛОЖЕНИЯ")
    print("="*70)
    
    graph = DependencyGraph()
    
  
    graph.add_dependency("WebApp", "React")
    graph.add_dependency("WebApp", "Redux")
    graph.add_dependency("WebApp", "API_Client")
    
    graph.add_dependency("React", "ReactDOM")
    graph.add_dependency("Redux", "React")
    
   
    graph.add_dependency("API_Client", "HTTP_Library")
    graph.add_dependency("API_Client", "Auth_Module")
    
    graph.add_dependency("Auth_Module", "JWT_Library")
    graph.add_dependency("Auth_Module", "Crypto")
    
    
    graph.add_dependency("Backend", "Database")
    graph.add_dependency("Backend", "ORM")
    graph.add_dependency("ORM", "Database")
    
    print("\nГраф зависимостей:")
    print(graph)
    
    
    print("\nПорядок сборки компонентов:")
    if graph.is_acyclic():
        order = graph.get_topological_order()
        for i, component in enumerate(order, 1):
            print(f"  {i}. {component}")
    else:
        print("✗ Невозможно собрать - есть циклы!")
    
    
    analyzer = DependencyAnalyzer(graph)
    
    print("\nАнализ зависимостей для 'WebApp':")
    
    bfs_deps = analyzer.find_dependencies_bfs("WebApp")
    print("\nBFS (по уровням):")
    for i, level in enumerate(bfs_deps, 1):
        print(f"  Уровень {i}: {', '.join(level)}")
    
    dfs_deps = analyzer.find_dependencies_dfs("WebApp")
    print(f"\nDFS (все зависимости): {len(dfs_deps)} компонентов")
    print(f"  {', '.join(sorted(dfs_deps))}")
    
    # Общие зависимости
    common = analyzer.find_common_dependencies(["WebApp", "Backend"])
    print(f"\nОбщие зависимости WebApp и Backend: {common}")
    
    # Визуализация
    print("\nСоздание визуализации...")
    visualizer = DependencyVisualizer(graph)
    visualizer.visualize(
        filename="webapp_dependencies.png",
        highlight_components=["WebApp", "React", "Backend"],
        figsize=(14, 10)
    )


def example_with_cycles():
    """
    Пример с циклическими зависимостями
    """
    print("\n" + "="*70)
    print("ПРИМЕР: ОБНАРУЖЕНИЕ ЦИКЛИЧЕСКИХ ЗАВИСИМОСТЕЙ")
    print("="*70)
    
    graph = DependencyGraph()
    
    # Создаем цикл: Module_A -> Module_B -> Module_C -> Module_A
    graph.add_dependency("Module_A", "Module_B")
    graph.add_dependency("Module_B", "Module_C")
    graph.add_dependency("Module_C", "Module_A")  # цикл!
    
    # Добавляем еще компоненты
    graph.add_dependency("Module_D", "Module_A")
    graph.add_dependency("Module_E", "Module_D")
    
    print("\nГраф с циклом:")
    print(graph)
    
    print("\nПроверка на циклы:")
    if graph.is_acyclic():
        print("✓ Граф ациклический")
    else:
        print("✗ Обнаружен цикл!")
        print("Проект нельзя собрать в текущем состоянии.")
    
    # Визуализация с подсветкой циклов
    print("\nСоздание визуализации с подсветкой циклов...")
    visualizer = DependencyVisualizer(graph)
    
    stats = visualizer.get_graph_stats()
    print("\nСтатистика:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    visualizer.visualize(
        filename="cyclic_dependencies.png",
        show_cycles=True
    )


def example_performance():
    """
    Пример производительности с кэшированием
    """
    print("\n" + "="*70)
    print("ПРИМЕР: ПРОИЗВОДИТЕЛЬНОСТЬ С КЭШИРОВАНИЕМ")
    print("="*70)
    
    import time
    
    # Создаем большой граф
    graph = DependencyGraph()
    
    # Цепочка зависимостей
    for i in range(20):
        graph.add_dependency(f"Component_{i}", f"Component_{i+1}")
    
    # Добавляем перекрестные зависимости
    for i in range(0, 15, 2):
        graph.add_dependency(f"Component_{i}", f"Component_{i+5}")
    
    analyzer = DependencyAnalyzer(graph)
    
    # Без кэша
    print("\nТест без кэширования:")
    start = time.time()
    for i in range(10):
        analyzer.find_dependencies_dfs("Component_0", use_cache=False)
    time_no_cache = time.time() - start
    print(f"  Время: {time_no_cache:.4f} сек")
    
    # С кэшем
    print("\nТест с кэшированием:")
    analyzer.clear_cache()
    start = time.time()
    for i in range(10):
        analyzer.find_dependencies_dfs("Component_0", use_cache=True)
    time_with_cache = time.time() - start
    print(f"  Время: {time_with_cache:.4f} сек")
    
    speedup = time_no_cache / time_with_cache if time_with_cache > 0 else 0
    print(f"\nУскорение: {speedup:.2f}x")


if __name__ == "__main__":
    # Запускаем все примеры
    example_real_project()
    example_with_cycles()
    example_performance()
    
    print("\n" + "="*70)
    print("ВСЕ ПРИМЕРЫ ВЫПОЛНЕНЫ")
    print("="*70)

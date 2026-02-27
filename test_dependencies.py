import unittest
from arc.dependency_graph import DependencyGraph
from arc.dependency_analyzer import DependencyAnalyzer


class TestDependencyGraph(unittest.TestCase):
    """
    Тесты для класса DependencyGraph
    """
    
    def setUp(self):
        """Создаем граф перед каждым тестом"""
        self.graph = DependencyGraph()
    
    def test_add_component(self):
        """Тест добавления компонента"""
        self.graph.add_component("A")
        self.assertIn("A", self.graph.components)
    
    def test_add_dependency(self):
        """Тест добавления зависимости"""
        self.graph.add_dependency("A", "B")
        self.assertIn("A", self.graph.components)
        self.assertIn("B", self.graph.components)
        self.assertIn("B", self.graph.get_direct_dependencies("A"))
    
    def test_acyclic_graph(self):
        """Тест ациклического графа"""
        self.graph.add_dependency("A", "B")
        self.graph.add_dependency("B", "C")
        self.graph.add_dependency("C", "D")
        
        self.assertTrue(self.graph.is_acyclic())
        order = self.graph.get_topological_order()
        self.assertIsNotNone(order)
        self.assertEqual(len(order), 4)
    
    def test_cyclic_graph(self):
        """Тест циклического графа"""
        self.graph.add_dependency("A", "B")
        self.graph.add_dependency("B", "C")
        self.graph.add_dependency("C", "A")  # цикл
        
        self.assertFalse(self.graph.is_acyclic())
        order = self.graph.get_topological_order()
        self.assertIsNone(order)
    
    def test_topological_order(self):
        """Тест топологической сортировки"""
        # A -> B, C
        # B -> D
        # C -> D
        self.graph.add_dependency("A", "B")
        self.graph.add_dependency("A", "C")
        self.graph.add_dependency("B", "D")
        self.graph.add_dependency("C", "D")
        
        order = self.graph.get_topological_order()
        self.assertIsNotNone(order)
        
        # D должен быть перед B и C
        d_index = order.index("D")
        b_index = order.index("B")
        c_index = order.index("C")
        self.assertLess(d_index, b_index)
        self.assertLess(d_index, c_index)
        
        # A должен быть последним
        self.assertEqual(order[-1], "A")
    
    def test_empty_graph(self):
        """Тест пустого графа"""
        self.assertTrue(self.graph.is_acyclic())
        order = self.graph.get_topological_order()
        self.assertEqual(order, [])


class TestDependencyAnalyzer(unittest.TestCase):
    """
    Тесты для класса DependencyAnalyzer
    """
    
    def setUp(self):
        """Создаем граф и анализатор"""
        self.graph = DependencyGraph()
        # A -> B, C
        # B -> D
        # C -> D, E
        # E -> B
        self.graph.add_dependency("A", "B")
        self.graph.add_dependency("A", "C")
        self.graph.add_dependency("B", "D")
        self.graph.add_dependency("C", "D")
        self.graph.add_dependency("C", "E")
        self.graph.add_dependency("E", "B")
        
        self.analyzer = DependencyAnalyzer(self.graph)
    
    def test_bfs_levels(self):
        """Тест BFS - поиск по уровням"""
        result = self.analyzer.find_dependencies_bfs("A")
        
        # Проверяем что есть уровни
        self.assertGreater(len(result), 0)
        
        # Первый уровень - прямые зависимости A
        first_level = result[0]
        self.assertIn("B", first_level)
        self.assertIn("C", first_level)
    
    def test_dfs_all_dependencies(self):
        """Тест DFS - все зависимости"""
        result = self.analyzer.find_dependencies_dfs("A")
        
        # Проверяем что нашли все зависимости
        expected = {"B", "C", "D", "E"}
        self.assertEqual(result, expected)
    
    def test_dfs_cache(self):
        """Тест кэширования DFS"""
        # Первый вызов
        result1 = self.analyzer.find_dependencies_dfs("A", use_cache=True)
        
        # Второй вызов должен использовать кэш
        result2 = self.analyzer.find_dependencies_dfs("A", use_cache=True)
        
        self.assertEqual(result1, result2)
        
        # Очистка кэша
        self.analyzer.clear_cache()
        result3 = self.analyzer.find_dependencies_dfs("A", use_cache=True)
        self.assertEqual(result1, result3)
    
    def test_dependency_tree(self):
        """Тест построения дерева зависимостей"""
        tree = self.analyzer.get_dependency_tree("A", max_depth=2)
        
        self.assertIn("A", tree)
        self.assertIsInstance(tree["A"], dict)
    
    def test_common_dependencies(self):
        """Тест поиска общих зависимостей"""
        # Общие зависимости B и C
        common = self.analyzer.find_common_dependencies(["B", "C"])
        
        # D - общая зависимость
        self.assertIn("D", common)
    
    def test_nonexistent_component(self):
        """Тест несуществующего компонента"""
        result_bfs = self.analyzer.find_dependencies_bfs("NonExistent")
        result_dfs = self.analyzer.find_dependencies_dfs("NonExistent")
        
        self.assertEqual(result_bfs, [])
        self.assertEqual(result_dfs, set())


class TestComplexScenarios(unittest.TestCase):
    """
    Тесты сложных сценариев
    """
    
    def test_large_graph(self):
        """Тест большого графа"""
        graph = DependencyGraph()
        
        # Создаем цепочку 100 компонентов
        for i in range(100):
            graph.add_dependency(f"C{i}", f"C{i+1}")
        
        self.assertTrue(graph.is_acyclic())
        order = graph.get_topological_order()
        self.assertEqual(len(order), 101)
    
    def test_multiple_cycles(self):
        """Тест нескольких циклов"""
        graph = DependencyGraph()
        
        # Первый цикл
        graph.add_dependency("A", "B")
        graph.add_dependency("B", "A")
        
        # Второй цикл
        graph.add_dependency("C", "D")
        graph.add_dependency("D", "C")
        
        self.assertFalse(graph.is_acyclic())
    
    def test_diamond_dependency(self):
        """Тест алмазной зависимости"""
        graph = DependencyGraph()
        
        # A -> B, C
        # B -> D
        # C -> D
        graph.add_dependency("A", "B")
        graph.add_dependency("A", "C")
        graph.add_dependency("B", "D")
        graph.add_dependency("C", "D")
        
        analyzer = DependencyAnalyzer(graph)
        deps = analyzer.find_dependencies_dfs("A")
        
        # D должен быть в зависимостях только один раз
        self.assertIn("D", deps)
        self.assertEqual(len(deps), 3)  # B, C, D


def run_tests():
    """
    Запуск всех тестов
    """
    print("="*70)
    print("ЗАПУСК ТЕСТОВ")
    print("="*70)
    
    # Создаем test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Добавляем все тесты
    suite.addTests(loader.loadTestsFromTestCase(TestDependencyGraph))
    suite.addTests(loader.loadTestsFromTestCase(TestDependencyAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestComplexScenarios))
    
    # Запускаем
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Результаты
    print("\n" + "="*70)
    if result.wasSuccessful():
        print("✓ ВСЕ ТЕСТЫ ПРОШЛИ УСПЕШНО!")
    else:
        print(f"✗ НЕКОТОРЫЕ ТЕСТЫ ПРОВАЛИЛИСЬ")
        print(f"  Провалено: {len(result.failures)}")
        print(f"  Ошибок: {len(result.errors)}")
    print("="*70)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    run_tests()

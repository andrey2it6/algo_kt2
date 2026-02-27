from collections import deque
from typing import List, Set, Dict
from arc.dependency_graph import DependencyGraph


class DependencyAnalyzer:
    """
    Класс для анализа зависимостей с помощью BFS и DFS
    """
    
    def __init__(self, graph: DependencyGraph):
        """
        Args:
            graph: граф зависимостей
        """
        self.graph = graph
        # кэш для DFS чтобы не пересчитывать
        self._dfs_cache: Dict[str, Set[str]] = {}
    
    def find_dependencies_bfs(self, start: str) -> List[List[str]]:
        """
        Найти все зависимости через BFS (поиск в ширину)
        Группирует зависимости по уровням
        
        Args:
            start: начальный компонент
            
        Returns:
            Список уровней, каждый уровень - список компонентов
        """
        if start not in self.graph.components:
            return []
        
        visited = set()
        result = []
        
        # очередь для BFS
        queue = deque([start])
        visited.add(start)
        
        while queue:
            # обрабатываем весь текущий уровень
            level_size = len(queue)
            current_level = []
            
            for _ in range(level_size):
                component = queue.popleft()
                
                # получаем все зависимости текущего компонента
                dependencies = self.graph.get_direct_dependencies(component)
                
                for dep in dependencies:
                    if dep not in visited:
                        visited.add(dep)
                        queue.append(dep)
                        current_level.append(dep)
            
            # добавляем уровень только если он не пустой
            if current_level:
                result.append(current_level)
        
        return result
    
    def find_dependencies_dfs(self, start: str, use_cache: bool = True) -> Set[str]:
        """
        Найти все зависимости через DFS (поиск в глубину)
        Находит все уникальные зависимости
        
        Args:
            start: начальный компонент
            use_cache: использовать кэширование результатов
            
        Returns:
            Множество всех зависимостей
        """
        if start not in self.graph.components:
            return set()
        
        # проверяем кэш
        if use_cache and start in self._dfs_cache:
            return self._dfs_cache[start].copy()
        
        visited = set()
        
        def dfs_helper(component: str):
            # получаем зависимости
            dependencies = self.graph.get_direct_dependencies(component)
            
            for dep in dependencies:
                if dep not in visited:
                    visited.add(dep)
                    # рекурсивно обходим
                    dfs_helper(dep)
        
        dfs_helper(start)
        
        # сохраняем в кэш
        if use_cache:
            self._dfs_cache[start] = visited.copy()
        
        return visited
    
    def clear_cache(self):
        """Очистить кэш DFS"""
        self._dfs_cache.clear()
    
    def get_dependency_tree(self, start: str, max_depth: int = None) -> Dict:
        """
        Получить дерево зависимостей в виде словаря
        
        Args:
            start: начальный компонент
            max_depth: максимальная глубина (если None - без ограничений)
            
        Returns:
            Дерево зависимостей
        """
        if start not in self.graph.components:
            return {}
        
        def build_tree(component: str, depth: int, visited: Set[str]) -> Dict:
            if max_depth is not None and depth >= max_depth:
                return {}
            
            if component in visited:
                return {"cyclic_reference": True}
            
            visited.add(component)
            tree = {}
            
            dependencies = self.graph.get_direct_dependencies(component)
            for dep in dependencies:
                tree[dep] = build_tree(dep, depth + 1, visited.copy())
            
            return tree
        
        return {start: build_tree(start, 0, set())}
    
    def find_common_dependencies(self, components: List[str]) -> Set[str]:
        """
        Найти общие зависимости для нескольких компонентов
        
        Args:
            components: список компонентов
            
        Returns:
            Множество общих зависимостей
        """
        if not components:
            return set()
        
        # находим зависимости для первого компонента
        common = self.find_dependencies_dfs(components[0])
        
        # пересекаем с зависимостями остальных
        for comp in components[1:]:
            deps = self.find_dependencies_dfs(comp)
            common = common.intersection(deps)
        
        return common

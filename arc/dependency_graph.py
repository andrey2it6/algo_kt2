from collections import defaultdict, deque
from typing import List, Optional, Set


class DependencyGraph:
    """
    Класс для построения и анализа графа зависимостей компонентов проекта
    """
    
    def __init__(self):
        # граф смежности - словарь списков
        self.graph = defaultdict(list)
        # множество всех компонентов
        self.components = set()
        # входящие степени вершин (для топологической сортировки)
        self.in_degree = defaultdict(int)
    
    def add_component(self, name: str) -> None:
        """
        Добавить компонент в граф
        
        Args:
            name: название компонента
        """
        if name not in self.components:
            self.components.add(name)
            # инициализируем пустой список зависимостей если его нет
            if name not in self.graph:
                self.graph[name] = []
    
    def add_dependency(self, from_component: str, to_component: str) -> None:
        """
        Добавить зависимость: from_component зависит от to_component
        
        Args:
            from_component: компонент который зависит
            to_component: компонент от которого зависят
        """
        # добавляем оба компонента если их нет
        self.add_component(from_component)
        self.add_component(to_component)
        
        # добавляем ребро from -> to
        self.graph[from_component].append(to_component)
        # увеличиваем входящую степень
        self.in_degree[to_component] += 1
    
    def is_acyclic(self) -> bool:
        """
        Проверка на отсутствие циклов через топологическую сортировку
        
        Returns:
            True если граф ациклический, False если есть циклы
        """
        return self.get_topological_order() is not None
    
    def get_topological_order(self) -> Optional[List[str]]:
        """
        Получить топологический порядок компонентов (порядок сборки)
        Использует алгоритм Кана
        
        Returns:
            Список компонентов в топологическом порядке или None если есть цикл
        """
        # копируем входящие степени чтобы не изменять оригинал
        in_deg = self.in_degree.copy()
        
        # очередь для компонентов с нулевой входящей степенью
        queue = deque()
        
        # находим все компоненты без зависимостей
        for component in self.components:
            if in_deg[component] == 0:
                queue.append(component)
        
        result = []
        
        while queue:
            # берем компонент из очереди
            current = queue.popleft()
            result.append(current)
            
            # для всех зависимых компонентов
            for neighbor in self.graph[current]:
                in_deg[neighbor] -= 1
                # если входящая степень стала 0 - добавляем в очередь
                if in_deg[neighbor] == 0:
                    queue.append(neighbor)
        
        # если обработали все компоненты - циклов нет
        if len(result) == len(self.components):
            return result
        else:
            # есть цикл
            return None
    
    def get_components(self) -> Set[str]:
        """
        Получить все компоненты графа
        
        Returns:
            Множество названий компонентов
        """
        return self.components.copy()
    
    def get_direct_dependencies(self, component: str) -> List[str]:
        """
        Получить прямые зависимости компонента
        
        Args:
            component: название компонента
            
        Returns:
            Список прямых зависимостей
        """
        return self.graph.get(component, []).copy()
    
    def __str__(self) -> str:
        """Строковое представление графа"""
        result = ["Граф зависимостей:"]
        for component in sorted(self.components):
            deps = self.graph[component]
            if deps:
                result.append(f"  {component} -> {', '.join(deps)}")
            else:
                result.append(f"  {component} (без зависимостей)")
        return "\n".join(result)

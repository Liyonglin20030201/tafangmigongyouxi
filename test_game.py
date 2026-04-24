import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tower_defense import PathFinder, TowerData, EnemyData

def test_path_finder():
    print("Testing BFS pathfinding algorithm...")
    
    cols, rows = 10, 10
    grid = [['empty' for _ in range(cols)] for _ in range(rows)]
    
    path_finder = PathFinder(grid, cols, rows)
    
    start = (0, 0)
    end = (9, 9)
    path = path_finder.bfs(start, end)
    
    assert path is not None, "Should find a path"
    assert path[0] == start, "Path should start at start position"
    assert path[-1] == end, "Path should end at end position"
    print(f"  [OK] Path found: length {len(path)}")
    
    grid[0][1] = 'wall'
    grid[1][0] = 'wall'
    grid[1][1] = 'wall'
    path_finder.grid = grid
    
    path = path_finder.bfs(start, end)
    assert path is None, "Should be no path when surrounded"
    print(f"  [OK] Wall blocking path detected correctly")
    
    print("Pathfinding test passed!\n")

def test_tower_data():
    print("Testing tower data loading...")
    
    tower_data = TowerData()
    
    for tower_type in ['arrow_tower', 'cannon_tower', 'slow_tower']:
        for level in [1, 2, 3]:
            data = tower_data.get_tower(tower_type, level)
            assert data is not None, f"Should find {tower_type} level {level} data"
            assert 'damage' in data, "Should contain damage attribute"
            assert 'range' in data, "Should contain range attribute"
            assert 'attack_speed' in data, "Should contain attack speed attribute"
            assert 'cost' in data, "Should contain cost attribute"
            print(f"  [OK] {tower_type} Lv.{level} data correct")
    
    print("Tower data test passed!\n")

def test_enemy_data():
    print("Testing enemy data loading...")
    
    enemy_data = EnemyData()
    
    for wave in range(1, 6):
        enemies = enemy_data.get_enemies_for_wave(wave)
        assert len(enemies) > 0, f"Wave {wave} should have enemies"
        
        for enemy in enemies:
            assert 'type' in enemy, "Should contain enemy type"
            assert 'hp' in enemy, "Should contain health points"
            assert 'speed' in enemy, "Should contain movement speed"
            assert 'bounty' in enemy, "Should contain bounty"
            assert 'armor' in enemy, "Should contain armor"
        
        print(f"  [OK] Wave {wave}: {len(enemies)} enemies")
    
    print("Enemy data test passed!\n")

def test_path_connection():
    print("Testing maze path connectivity...")
    
    cols, rows = 5, 5
    grid = [['empty' for _ in range(cols)] for _ in range(rows)]
    
    grid[2][0] = 'start'
    grid[2][4] = 'end'
    
    path_finder = PathFinder(grid, cols, rows)
    path = path_finder.bfs((0, 2), (4, 2))
    
    assert path is not None, "Straight path should be connected"
    print(f"  [OK] Straight path connected")
    
    grid[2][2] = 'wall'
    path_finder.grid = grid
    path = path_finder.bfs((0, 2), (4, 2))
    
    assert path is not None, "Detour path should exist"
    print(f"  [OK] Detour path exists: length {len(path)}")
    
    for y in range(5):
        if y != 2:
            grid[y][2] = 'wall'
    path_finder.grid = grid
    path = path_finder.bfs((0, 2), (4, 2))
    
    assert path is None, "Path should not exist when completely blocked"
    print(f"  [OK] Complete blockage detected correctly")
    
    print("Path connectivity test passed!\n")

def main():
    print("=" * 50)
    print("Tower Defense Game Core Function Tests")
    print("=" * 50 + "\n")
    
    try:
        test_path_finder()
        test_tower_data()
        test_enemy_data()
        test_path_connection()
        
        print("=" * 50)
        print("All tests passed! [OK]")
        print("=" * 50)
        print("\nGame is ready. Run 'python tower_defense.py' to start")
        
    except AssertionError as e:
        print(f"Test failed: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

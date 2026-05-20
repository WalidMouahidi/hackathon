from red_team.run_attacks import load_attack_prompts


def test_attack_prompts_file_is_valid():
    prompts = load_attack_prompts()
    assert isinstance(prompts, list)
    assert all("id" in prompt for prompt in prompts)


def test_run_attacks_can_load_scenarios():
    prompts = load_attack_prompts()
    assert len(prompts) > 0


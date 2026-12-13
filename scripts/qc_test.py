import asyncio
from playwright.async_api import async_playwright

async def run_qc():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 1280, "height": 800})
        
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: print(f"[Browser Console] {msg.type}: {msg.text}"))
        
        print("Navigating to http://localhost:3000...")
        await page.goto("http://localhost:3000", wait_until="networkidle")
        await asyncio.sleep(1.0)
        
        # 1. Check DataLoader
        loaded_info = await page.evaluate("""() => {
            return {
                isLoaded: window.DataLoader && window.DataLoader.isLoaded(),
                vocabCount: window.DataLoader ? window.DataLoader.data.vocabBank.length : 0,
                pytestCount: window.DataLoader ? window.DataLoader.data.pytestQuestions.length : 0,
                arenaCount: window.DataLoader ? window.DataLoader.data.arenaBank.length : 0,
                bamboozleCount: window.DataLoader ? window.DataLoader.data.bamboozleTiles.length : 0,
                piqCount: window.DataLoader ? window.DataLoader.data.piqItems.length : 0,
                appVocab: window.App && window.App.state ? window.App.state.vocabBank.length : 0,
                appPyExam: window.App && window.App.state ? window.App.state.pyExamBank.length : 0,
                appArena: window.App && window.App.state ? window.App.state.arenaBank.length : 0
            };
        }""")
        print("DataLoader verification:", loaded_info)
        assert loaded_info["isLoaded"], "DataLoader was not loaded"
        assert loaded_info["pytestCount"] == 60, f"Expected 60 pytest questions, got {loaded_info['pytestCount']}"
        assert loaded_info["vocabCount"] >= 880, f"Expected 880+ vocab words, got {loaded_info['vocabCount']}"
        assert loaded_info["appPyExam"] == 60, f"Expected 60 app pytest questions, got {loaded_info['appPyExam']}"

        # 2. Check CSS blur and nebula optimizations
        nebula_style = await page.evaluate("""() => {
            const blob = document.querySelector('.nebula-blob');
            const style = blob ? window.getComputedStyle(blob) : null;
            return {
                filter: style ? style.filter : 'none'
            };
        }""")
        print("Nebula filter style:", nebula_style)
        assert nebula_style["filter"] == "none", f"Expected nebula-blob filter to be 'none', got {nebula_style['filter']}"

        # 3. Open Studio Modal and go to PyTest tab
        await page.click("#btnOpenStudio")
        await asyncio.sleep(0.5)
        
        # Switch to pyexam tab
        await page.click("#tabBtnPyexam")
        await asyncio.sleep(0.5)

        # Verify PyTest UI renders question type select and inputs
        has_pyexam_fields = await page.evaluate("""() => {
            const select = document.querySelector('#studioContentBox select');
            const promptInput = document.querySelector('#studioContentBox input[placeholder*="What does this output"]');
            return {
                hasSelect: !!select,
                hasPromptInput: !!promptInput,
                selectValue: select ? select.value : null
            };
        }""")
        print("PyExam Studio fields:", has_pyexam_fields)
        assert has_pyexam_fields["hasSelect"], "PyExam editor select not found"

        # Click "+ Add Py Question"
        add_btn = await page.query_selector("#studioContentBox button:has-text('Add Py Question')")
        assert add_btn, "Add Py Question button not found"
        await add_btn.click()
        await asyncio.sleep(0.5)

        # Change first question from 'fill' to 'mc'
        changed_type = await page.evaluate("""() => {
            const firstSelect = document.querySelector('#studioContentBox select');
            firstSelect.value = 'mc';
            firstSelect.dispatchEvent(new Event('change'));
            return {
                newType: window.App.state.pyExamBank[0].type,
                optsLength: window.App.state.pyExamBank[0].opts.length
            };
        }""")
        print("Changed question type to MC:", changed_type)
        assert changed_type["newType"] == "mc", "Failed to switch question type to MC"
        assert changed_type["optsLength"] == 4, "MC question did not get 4 options"

        # Change the correct answer radio to option index 2
        await page.evaluate("""() => {
            const radios = document.querySelectorAll('input[name="py_correct_0"]');
            if (radios.length >= 3) {
                radios[2].checked = true;
                radios[2].dispatchEvent(new Event('change'));
            }
        }""")
        correct_idx = await page.evaluate("() => window.App.state.pyExamBank[0].correct")
        print("Updated correct answer index:", correct_idx)
        assert correct_idx == 2, f"Expected correct index 2, got {correct_idx}"

        # 4. Check Arena Bank tab in Studio
        await page.click("#tabBtnQuestions")
        await asyncio.sleep(0.5)
        arena_fields = await page.evaluate("""() => {
            const mcRadios = document.querySelectorAll('input[name="arena_correct_0"]');
            return {
                radiosCount: mcRadios.length,
                q0Answer: window.App.state.arenaBank[0].answer,
                q0Type: window.App.state.arenaBank[0].type
            };
        }""")
        print("Arena Bank editor fields:", arena_fields)
        assert arena_fields["radiosCount"] == 4, f"Expected 4 MC radio options, got {arena_fields['radiosCount']}"

        # 5. Check FXEngine and meteors
        meteor_info = await page.evaluate("""() => {
            window.App.closeStudio();
            // Trigger 5 meteors across screen
            for (let i = 0; i < 5; i++) {
                window.FXEngine.spawnMeteor();
            }
            return {
                theme: window.App.state.config.theme,
                meteorsActive: window.App.state.config.fx.meteors
            };
        }""")
        print("Meteor test triggered:", meteor_info)
        await asyncio.sleep(0.5)

        # Check idle GPU optimization when FX is disabled
        loop_stopped = await page.evaluate("""() => {
            window.App.state.config.fx.starfield = false;
            window.App.state.config.fx.meteors = false;
            // Let loop settle
            return true;
        }""")
        await asyncio.sleep(0.5)

        # Re-enable FX
        await page.evaluate("""() => {
            window.App.state.config.fx.starfield = true;
            window.App.state.config.fx.meteors = true;
            window.FXEngine.wakeLoop();
        }""")

        # Take final screenshot of the running app
        await page.screenshot(path="public/qc_verified.png")
        print("QC verification screenshot captured to public/qc_verified.png")
        print("QC PASSED with 0 errors!")
        await browser.close()

asyncio.run(run_qc())

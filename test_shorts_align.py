import unittest
from shorts_align import norm, phrases, units_for, caption_words

def sample(text, start=0.0):
    return [{"word": w, "start": start+i*.4, "end": start+i*.4+.3} for i,w in enumerate(text.split())]

def corpus(*takes):
    return {"sources":[{"source":f"take-{i}","info":{"duration":20},"words":sample(t)} for i,t in enumerate(takes)],"spoken_script":""}

class AlignmentTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(norm("Hello, WORLD! 42"), ["hello","world","42"])
    def test_split(self):
        self.assertEqual(phrases("1. First line.\n2. Second line!"),["First line.","Second line!"])
    def test_select_take(self):
        result=units_for(corpus("A blue sky","A clear sky"),"A clear sky")
        self.assertEqual(result[0]["source"],"take-1")
        self.assertEqual(result[0]["text"],"A clear sky")
    def test_missing(self):
        with self.assertRaises(ValueError):
            units_for(corpus("A blue sky"),"Completely absent")
    def test_one_word(self):
        self.assertEqual(units_for(corpus("blue sky"),"sky")[0]["text"],"sky")
    def test_no_reuse(self):
        with self.assertRaises(ValueError):
            units_for(corpus("blue sky"),"blue sky. blue sky.")
    def test_caption_projection(self):
        data=corpus("One two three")
        cuts=[{"source":"take-0","start":.4,"end":.7},{"source":"take-0","start":0,"end":.3}]
        words=caption_words(data,cuts,30)
        self.assertEqual([w["word"] for w in words],["two","One"])
        self.assertAlmostEqual(words[1]["start"],.3)
        self.assertTrue(all(w["start"]<w["end"] for w in words))
    def test_empty_script(self):
        with self.assertRaises(ValueError):
            units_for(corpus("blue sky"),"")

if __name__=="__main__":
    unittest.main()

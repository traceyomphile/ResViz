import {describe, expect, it} from 'vitest';

import {validateFormula, validateKBFile} from '@resviz/types/validator';


describe('formula validation', () => {
    it.each([
        'A',
        'Applicant',
        '(A & B)',
        'A -> B',
        'A → B',
        '~A',
        'A <-> B',
        'A ↔ B',
    ])('accepts valid formula %s', (formula) => {
        expect(validateFormula(formula)).toEqual({valid: true});
    });

    it.each(['', 'A ->', '(A & B', 'A + B', '()', 'A B', '_Invalid']) (
        'rejects invalid formula %s',
        (formula) => expect(validateFormula(formula).valid).toBe(false),
    );
});

describe('uploaded knowledge-base validation', () => {
    it.each(['\n', '\r\n'])('accepts valid line-based KB files (%j)', async (newline) => {
        const result = await validateKBFile(new File([`A${newline}A -> B`], 'rules.kb'));
        expect(result).toEqual({valid: true, errors: []});
    });

    it('reports the line number of an invalid text formula', async () => {
        const result = await validateKBFile(new File(['A\r\nB ->'], 'rules.txt'));
        expect(result.valid).toBe(false);
        expect(result.errors[0]).toMatchObject({line: 2, formula: 'B ->'});
    });

    it('accepts a JSON formulas array', async () => {
        const result = await validateKBFile(new File(['{"formulas":["A","A -> B"]}'], 'rules.json'));
        expect(result.valid).toBe(true);
    });

    it('rejects malformed JSON', async () => {
        const result = await validateKBFile(new File(['{'], 'rules.json'));
        expect(result.valid).toBe(false);
        expect(result.errors[0].error).toMatch(/not valid JSON/i);
    });

    it('rejects unsupported extensions', async () => {
        const result = await validateKBFile(new File(['A'], 'rules.csv'));
        expect(result.valid).toBe(false);
        expect(result.errors[0].error).toMatch(/Only .txt, .kb and .json/i);
    });

    it('rejects empty files', async () => {
        const result = await validateKBFile(new File([''], 'rules.txt'));
        expect(result.valid).toBe(false);
        expect(result.errors[0].error).toMatch(/empty/i);
    });

    it('rejects files larger than 5 MiB', async () => {
        const oversized = {
            name: 'rules.txt',
            size: 5 * 1024 ** 2 + 1,
            text: async () => 'A',
        } as File;
        const result = await validateKBFile(oversized);
        expect(result.valid).toBe(false);
        expect(result.errors[0].error).toMatch(/larger than 5 MB/i);
    });
});

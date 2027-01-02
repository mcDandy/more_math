# Generated from MathExpr.g4 by ANTLR 4.9.3
from antlr4 import *
if __name__ is not None and "." in __name__:
    from .MathExprParser import MathExprParser
else:
    from MathExprParser import MathExprParser

# This class defines a complete listener for a parse tree produced by MathExprParser.
class MathExprListener(ParseTreeListener):

    # Enter a parse tree produced by MathExprParser#start.
    def enterStart(self, ctx:MathExprParser.StartContext):
        pass

    # Exit a parse tree produced by MathExprParser#start.
    def exitStart(self, ctx:MathExprParser.StartContext):
        pass


    # Enter a parse tree produced by MathExprParser#FunctionDef.
    def enterFunctionDef(self, ctx:MathExprParser.FunctionDefContext):
        pass

    # Exit a parse tree produced by MathExprParser#FunctionDef.
    def exitFunctionDef(self, ctx:MathExprParser.FunctionDefContext):
        pass


    # Enter a parse tree produced by MathExprParser#varDef.
    def enterVarDef(self, ctx:MathExprParser.VarDefContext):
        pass

    # Exit a parse tree produced by MathExprParser#varDef.
    def exitVarDef(self, ctx:MathExprParser.VarDefContext):
        pass


    # Enter a parse tree produced by MathExprParser#destructureTarget.
    def enterDestructureTarget(self, ctx:MathExprParser.DestructureTargetContext):
        pass

    # Exit a parse tree produced by MathExprParser#destructureTarget.
    def exitDestructureTarget(self, ctx:MathExprParser.DestructureTargetContext):
        pass


    # Enter a parse tree produced by MathExprParser#variableList.
    def enterVariableList(self, ctx:MathExprParser.VariableListContext):
        pass

    # Exit a parse tree produced by MathExprParser#variableList.
    def exitVariableList(self, ctx:MathExprParser.VariableListContext):
        pass


    # Enter a parse tree produced by MathExprParser#assignmentOperator.
    def enterAssignmentOperator(self, ctx:MathExprParser.AssignmentOperatorContext):
        pass

    # Exit a parse tree produced by MathExprParser#assignmentOperator.
    def exitAssignmentOperator(self, ctx:MathExprParser.AssignmentOperatorContext):
        pass


    # Enter a parse tree produced by MathExprParser#paramList.
    def enterParamList(self, ctx:MathExprParser.ParamListContext):
        pass

    # Exit a parse tree produced by MathExprParser#paramList.
    def exitParamList(self, ctx:MathExprParser.ParamListContext):
        pass


    # Enter a parse tree produced by MathExprParser#IfStatement.
    def enterIfStatement(self, ctx:MathExprParser.IfStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#IfStatement.
    def exitIfStatement(self, ctx:MathExprParser.IfStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#FunctionDefStatement.
    def enterFunctionDefStatement(self, ctx:MathExprParser.FunctionDefStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#FunctionDefStatement.
    def exitFunctionDefStatement(self, ctx:MathExprParser.FunctionDefStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#DoWhileStatement.
    def enterDoWhileStatement(self, ctx:MathExprParser.DoWhileStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#DoWhileStatement.
    def exitDoWhileStatement(self, ctx:MathExprParser.DoWhileStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#WhileStatement.
    def enterWhileStatement(self, ctx:MathExprParser.WhileStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#WhileStatement.
    def exitWhileStatement(self, ctx:MathExprParser.WhileStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#BlockStatement.
    def enterBlockStatement(self, ctx:MathExprParser.BlockStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#BlockStatement.
    def exitBlockStatement(self, ctx:MathExprParser.BlockStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#BreakStatement.
    def enterBreakStatement(self, ctx:MathExprParser.BreakStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#BreakStatement.
    def exitBreakStatement(self, ctx:MathExprParser.BreakStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#ContinueStatement.
    def enterContinueStatement(self, ctx:MathExprParser.ContinueStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#ContinueStatement.
    def exitContinueStatement(self, ctx:MathExprParser.ContinueStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#ReturnStatement.
    def enterReturnStatement(self, ctx:MathExprParser.ReturnStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#ReturnStatement.
    def exitReturnStatement(self, ctx:MathExprParser.ReturnStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#VarDefStmt.
    def enterVarDefStmt(self, ctx:MathExprParser.VarDefStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#VarDefStmt.
    def exitVarDefStmt(self, ctx:MathExprParser.VarDefStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#ForStatement.
    def enterForStatement(self, ctx:MathExprParser.ForStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#ForStatement.
    def exitForStatement(self, ctx:MathExprParser.ForStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#ExprStatement.
    def enterExprStatement(self, ctx:MathExprParser.ExprStatementContext):
        pass

    # Exit a parse tree produced by MathExprParser#ExprStatement.
    def exitExprStatement(self, ctx:MathExprParser.ExprStatementContext):
        pass


    # Enter a parse tree produced by MathExprParser#ifStmt.
    def enterIfStmt(self, ctx:MathExprParser.IfStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#ifStmt.
    def exitIfStmt(self, ctx:MathExprParser.IfStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#doWhileStmt.
    def enterDoWhileStmt(self, ctx:MathExprParser.DoWhileStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#doWhileStmt.
    def exitDoWhileStmt(self, ctx:MathExprParser.DoWhileStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#whileStmt.
    def enterWhileStmt(self, ctx:MathExprParser.WhileStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#whileStmt.
    def exitWhileStmt(self, ctx:MathExprParser.WhileStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#forStmt.
    def enterForStmt(self, ctx:MathExprParser.ForStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#forStmt.
    def exitForStmt(self, ctx:MathExprParser.ForStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#block.
    def enterBlock(self, ctx:MathExprParser.BlockContext):
        pass

    # Exit a parse tree produced by MathExprParser#block.
    def exitBlock(self, ctx:MathExprParser.BlockContext):
        pass


    # Enter a parse tree produced by MathExprParser#dictEntryList.
    def enterDictEntryList(self, ctx:MathExprParser.DictEntryListContext):
        pass

    # Exit a parse tree produced by MathExprParser#dictEntryList.
    def exitDictEntryList(self, ctx:MathExprParser.DictEntryListContext):
        pass


    # Enter a parse tree produced by MathExprParser#dictEntry.
    def enterDictEntry(self, ctx:MathExprParser.DictEntryContext):
        pass

    # Exit a parse tree produced by MathExprParser#dictEntry.
    def exitDictEntry(self, ctx:MathExprParser.DictEntryContext):
        pass


    # Enter a parse tree produced by MathExprParser#breakStmt.
    def enterBreakStmt(self, ctx:MathExprParser.BreakStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#breakStmt.
    def exitBreakStmt(self, ctx:MathExprParser.BreakStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#continueStmt.
    def enterContinueStmt(self, ctx:MathExprParser.ContinueStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#continueStmt.
    def exitContinueStmt(self, ctx:MathExprParser.ContinueStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#returnStmt.
    def enterReturnStmt(self, ctx:MathExprParser.ReturnStmtContext):
        pass

    # Exit a parse tree produced by MathExprParser#returnStmt.
    def exitReturnStmt(self, ctx:MathExprParser.ReturnStmtContext):
        pass


    # Enter a parse tree produced by MathExprParser#expr.
    def enterExpr(self, ctx:MathExprParser.ExprContext):
        pass

    # Exit a parse tree produced by MathExprParser#expr.
    def exitExpr(self, ctx:MathExprParser.ExprContext):
        pass


    # Enter a parse tree produced by MathExprParser#assignmentExpr.
    def enterAssignmentExpr(self, ctx:MathExprParser.AssignmentExprContext):
        pass

    # Exit a parse tree produced by MathExprParser#assignmentExpr.
    def exitAssignmentExpr(self, ctx:MathExprParser.AssignmentExprContext):
        pass


    # Enter a parse tree produced by MathExprParser#LambdaExp.
    def enterLambdaExp(self, ctx:MathExprParser.LambdaExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#LambdaExp.
    def exitLambdaExp(self, ctx:MathExprParser.LambdaExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#TernaryExp.
    def enterTernaryExp(self, ctx:MathExprParser.TernaryExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#TernaryExp.
    def exitTernaryExp(self, ctx:MathExprParser.TernaryExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToRelational.
    def enterToRelational(self, ctx:MathExprParser.ToRelationalContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToRelational.
    def exitToRelational(self, ctx:MathExprParser.ToRelationalContext):
        pass


    # Enter a parse tree produced by MathExprParser#EqExp.
    def enterEqExp(self, ctx:MathExprParser.EqExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#EqExp.
    def exitEqExp(self, ctx:MathExprParser.EqExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#NeExp.
    def enterNeExp(self, ctx:MathExprParser.NeExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#NeExp.
    def exitNeExp(self, ctx:MathExprParser.NeExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToShift.
    def enterToShift(self, ctx:MathExprParser.ToShiftContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToShift.
    def exitToShift(self, ctx:MathExprParser.ToShiftContext):
        pass


    # Enter a parse tree produced by MathExprParser#LtExp.
    def enterLtExp(self, ctx:MathExprParser.LtExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#LtExp.
    def exitLtExp(self, ctx:MathExprParser.LtExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#GeExp.
    def enterGeExp(self, ctx:MathExprParser.GeExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#GeExp.
    def exitGeExp(self, ctx:MathExprParser.GeExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#LeExp.
    def enterLeExp(self, ctx:MathExprParser.LeExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#LeExp.
    def exitLeExp(self, ctx:MathExprParser.LeExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#GtExp.
    def enterGtExp(self, ctx:MathExprParser.GtExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#GtExp.
    def exitGtExp(self, ctx:MathExprParser.GtExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#AddExp.
    def enterAddExp(self, ctx:MathExprParser.AddExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#AddExp.
    def exitAddExp(self, ctx:MathExprParser.AddExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToMul.
    def enterToMul(self, ctx:MathExprParser.ToMulContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToMul.
    def exitToMul(self, ctx:MathExprParser.ToMulContext):
        pass


    # Enter a parse tree produced by MathExprParser#SubExp.
    def enterSubExp(self, ctx:MathExprParser.SubExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#SubExp.
    def exitSubExp(self, ctx:MathExprParser.SubExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#MulExp.
    def enterMulExp(self, ctx:MathExprParser.MulExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#MulExp.
    def exitMulExp(self, ctx:MathExprParser.MulExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ModExp.
    def enterModExp(self, ctx:MathExprParser.ModExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#ModExp.
    def exitModExp(self, ctx:MathExprParser.ModExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#FloorDivExp.
    def enterFloorDivExp(self, ctx:MathExprParser.FloorDivExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#FloorDivExp.
    def exitFloorDivExp(self, ctx:MathExprParser.FloorDivExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#DivExp.
    def enterDivExp(self, ctx:MathExprParser.DivExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#DivExp.
    def exitDivExp(self, ctx:MathExprParser.DivExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToPow.
    def enterToPow(self, ctx:MathExprParser.ToPowContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToPow.
    def exitToPow(self, ctx:MathExprParser.ToPowContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToAdd.
    def enterToAdd(self, ctx:MathExprParser.ToAddContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToAdd.
    def exitToAdd(self, ctx:MathExprParser.ToAddContext):
        pass


    # Enter a parse tree produced by MathExprParser#RShiftExp.
    def enterRShiftExp(self, ctx:MathExprParser.RShiftExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#RShiftExp.
    def exitRShiftExp(self, ctx:MathExprParser.RShiftExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#LShiftExp.
    def enterLShiftExp(self, ctx:MathExprParser.LShiftExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#LShiftExp.
    def exitLShiftExp(self, ctx:MathExprParser.LShiftExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#PowExp.
    def enterPowExp(self, ctx:MathExprParser.PowExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#PowExp.
    def exitPowExp(self, ctx:MathExprParser.PowExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToUnary.
    def enterToUnary(self, ctx:MathExprParser.ToUnaryContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToUnary.
    def exitToUnary(self, ctx:MathExprParser.ToUnaryContext):
        pass


    # Enter a parse tree produced by MathExprParser#UnaryPlus.
    def enterUnaryPlus(self, ctx:MathExprParser.UnaryPlusContext):
        pass

    # Exit a parse tree produced by MathExprParser#UnaryPlus.
    def exitUnaryPlus(self, ctx:MathExprParser.UnaryPlusContext):
        pass


    # Enter a parse tree produced by MathExprParser#UnaryMinus.
    def enterUnaryMinus(self, ctx:MathExprParser.UnaryMinusContext):
        pass

    # Exit a parse tree produced by MathExprParser#UnaryMinus.
    def exitUnaryMinus(self, ctx:MathExprParser.UnaryMinusContext):
        pass


    # Enter a parse tree produced by MathExprParser#PreIncrement.
    def enterPreIncrement(self, ctx:MathExprParser.PreIncrementContext):
        pass

    # Exit a parse tree produced by MathExprParser#PreIncrement.
    def exitPreIncrement(self, ctx:MathExprParser.PreIncrementContext):
        pass


    # Enter a parse tree produced by MathExprParser#PreDecrement.
    def enterPreDecrement(self, ctx:MathExprParser.PreDecrementContext):
        pass

    # Exit a parse tree produced by MathExprParser#PreDecrement.
    def exitPreDecrement(self, ctx:MathExprParser.PreDecrementContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToIndex.
    def enterToIndex(self, ctx:MathExprParser.ToIndexContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToIndex.
    def exitToIndex(self, ctx:MathExprParser.ToIndexContext):
        pass


    # Enter a parse tree produced by MathExprParser#CallExp.
    def enterCallExp(self, ctx:MathExprParser.CallExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#CallExp.
    def exitCallExp(self, ctx:MathExprParser.CallExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#IndexExp.
    def enterIndexExp(self, ctx:MathExprParser.IndexExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#IndexExp.
    def exitIndexExp(self, ctx:MathExprParser.IndexExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToAtom.
    def enterToAtom(self, ctx:MathExprParser.ToAtomContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToAtom.
    def exitToAtom(self, ctx:MathExprParser.ToAtomContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceWithStep.
    def enterSliceWithStep(self, ctx:MathExprParser.SliceWithStepContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceWithStep.
    def exitSliceWithStep(self, ctx:MathExprParser.SliceWithStepContext):
        pass


    # Enter a parse tree produced by MathExprParser#Slice.
    def enterSlice(self, ctx:MathExprParser.SliceContext):
        pass

    # Exit a parse tree produced by MathExprParser#Slice.
    def exitSlice(self, ctx:MathExprParser.SliceContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceColonStartStep.
    def enterSliceColonStartStep(self, ctx:MathExprParser.SliceColonStartStepContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceColonStartStep.
    def exitSliceColonStartStep(self, ctx:MathExprParser.SliceColonStartStepContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceColonStart.
    def enterSliceColonStart(self, ctx:MathExprParser.SliceColonStartContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceColonStart.
    def exitSliceColonStart(self, ctx:MathExprParser.SliceColonStartContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceExprColonStep.
    def enterSliceExprColonStep(self, ctx:MathExprParser.SliceExprColonStepContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceExprColonStep.
    def exitSliceExprColonStep(self, ctx:MathExprParser.SliceExprColonStepContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceExpr.
    def enterSliceExpr(self, ctx:MathExprParser.SliceExprContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceExpr.
    def exitSliceExpr(self, ctx:MathExprParser.SliceExprContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceColonStep.
    def enterSliceColonStep(self, ctx:MathExprParser.SliceColonStepContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceColonStep.
    def exitSliceColonStep(self, ctx:MathExprParser.SliceColonStepContext):
        pass


    # Enter a parse tree produced by MathExprParser#SliceOnly.
    def enterSliceOnly(self, ctx:MathExprParser.SliceOnlyContext):
        pass

    # Exit a parse tree produced by MathExprParser#SliceOnly.
    def exitSliceOnly(self, ctx:MathExprParser.SliceOnlyContext):
        pass


    # Enter a parse tree produced by MathExprParser#IndexOnly.
    def enterIndexOnly(self, ctx:MathExprParser.IndexOnlyContext):
        pass

    # Exit a parse tree produced by MathExprParser#IndexOnly.
    def exitIndexOnly(self, ctx:MathExprParser.IndexOnlyContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func0Exp.
    def enterFunc0Exp(self, ctx:MathExprParser.Func0ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func0Exp.
    def exitFunc0Exp(self, ctx:MathExprParser.Func0ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func1Exp.
    def enterFunc1Exp(self, ctx:MathExprParser.Func1ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func1Exp.
    def exitFunc1Exp(self, ctx:MathExprParser.Func1ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func2Exp.
    def enterFunc2Exp(self, ctx:MathExprParser.Func2ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func2Exp.
    def exitFunc2Exp(self, ctx:MathExprParser.Func2ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func3Exp.
    def enterFunc3Exp(self, ctx:MathExprParser.Func3ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func3Exp.
    def exitFunc3Exp(self, ctx:MathExprParser.Func3ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func4Exp.
    def enterFunc4Exp(self, ctx:MathExprParser.Func4ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func4Exp.
    def exitFunc4Exp(self, ctx:MathExprParser.Func4ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#Func5Exp.
    def enterFunc5Exp(self, ctx:MathExprParser.Func5ExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#Func5Exp.
    def exitFunc5Exp(self, ctx:MathExprParser.Func5ExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#FuncNExp.
    def enterFuncNExp(self, ctx:MathExprParser.FuncNExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#FuncNExp.
    def exitFuncNExp(self, ctx:MathExprParser.FuncNExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#FuncNoiseExp.
    def enterFuncNoiseExp(self, ctx:MathExprParser.FuncNoiseExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#FuncNoiseExp.
    def exitFuncNoiseExp(self, ctx:MathExprParser.FuncNoiseExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#PostIncrement.
    def enterPostIncrement(self, ctx:MathExprParser.PostIncrementContext):
        pass

    # Exit a parse tree produced by MathExprParser#PostIncrement.
    def exitPostIncrement(self, ctx:MathExprParser.PostIncrementContext):
        pass


    # Enter a parse tree produced by MathExprParser#PostDecrement.
    def enterPostDecrement(self, ctx:MathExprParser.PostDecrementContext):
        pass

    # Exit a parse tree produced by MathExprParser#PostDecrement.
    def exitPostDecrement(self, ctx:MathExprParser.PostDecrementContext):
        pass


    # Enter a parse tree produced by MathExprParser#VariableExp.
    def enterVariableExp(self, ctx:MathExprParser.VariableExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#VariableExp.
    def exitVariableExp(self, ctx:MathExprParser.VariableExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#NumberExp.
    def enterNumberExp(self, ctx:MathExprParser.NumberExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#NumberExp.
    def exitNumberExp(self, ctx:MathExprParser.NumberExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ConstantExp.
    def enterConstantExp(self, ctx:MathExprParser.ConstantExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#ConstantExp.
    def exitConstantExp(self, ctx:MathExprParser.ConstantExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanExp.
    def enterNanExp(self, ctx:MathExprParser.NanExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanExp.
    def exitNanExp(self, ctx:MathExprParser.NanExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#InfExp.
    def enterInfExp(self, ctx:MathExprParser.InfExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#InfExp.
    def exitInfExp(self, ctx:MathExprParser.InfExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#BooleanExp.
    def enterBooleanExp(self, ctx:MathExprParser.BooleanExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#BooleanExp.
    def exitBooleanExp(self, ctx:MathExprParser.BooleanExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#StringExp.
    def enterStringExp(self, ctx:MathExprParser.StringExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#StringExp.
    def exitStringExp(self, ctx:MathExprParser.StringExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ParenExp.
    def enterParenExp(self, ctx:MathExprParser.ParenExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#ParenExp.
    def exitParenExp(self, ctx:MathExprParser.ParenExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#AbsExp.
    def enterAbsExp(self, ctx:MathExprParser.AbsExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#AbsExp.
    def exitAbsExp(self, ctx:MathExprParser.AbsExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ListExp.
    def enterListExp(self, ctx:MathExprParser.ListExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#ListExp.
    def exitListExp(self, ctx:MathExprParser.ListExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#DictExp.
    def enterDictExp(self, ctx:MathExprParser.DictExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#DictExp.
    def exitDictExp(self, ctx:MathExprParser.DictExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#NoneExp.
    def enterNoneExp(self, ctx:MathExprParser.NoneExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#NoneExp.
    def exitNoneExp(self, ctx:MathExprParser.NoneExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#BreakExp.
    def enterBreakExp(self, ctx:MathExprParser.BreakExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#BreakExp.
    def exitBreakExp(self, ctx:MathExprParser.BreakExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#ContinueExp.
    def enterContinueExp(self, ctx:MathExprParser.ContinueExpContext):
        pass

    # Exit a parse tree produced by MathExprParser#ContinueExp.
    def exitContinueExp(self, ctx:MathExprParser.ContinueExpContext):
        pass


    # Enter a parse tree produced by MathExprParser#exprList.
    def enterExprList(self, ctx:MathExprParser.ExprListContext):
        pass

    # Exit a parse tree produced by MathExprParser#exprList.
    def exitExprList(self, ctx:MathExprParser.ExprListContext):
        pass


    # Enter a parse tree produced by MathExprParser#TimestampFunc.
    def enterTimestampFunc(self, ctx:MathExprParser.TimestampFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TimestampFunc.
    def exitTimestampFunc(self, ctx:MathExprParser.TimestampFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SinFunc.
    def enterSinFunc(self, ctx:MathExprParser.SinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SinFunc.
    def exitSinFunc(self, ctx:MathExprParser.SinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CosFunc.
    def enterCosFunc(self, ctx:MathExprParser.CosFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CosFunc.
    def exitCosFunc(self, ctx:MathExprParser.CosFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TanFunc.
    def enterTanFunc(self, ctx:MathExprParser.TanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TanFunc.
    def exitTanFunc(self, ctx:MathExprParser.TanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AsinFunc.
    def enterAsinFunc(self, ctx:MathExprParser.AsinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AsinFunc.
    def exitAsinFunc(self, ctx:MathExprParser.AsinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AcosFunc.
    def enterAcosFunc(self, ctx:MathExprParser.AcosFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AcosFunc.
    def exitAcosFunc(self, ctx:MathExprParser.AcosFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AtanFunc.
    def enterAtanFunc(self, ctx:MathExprParser.AtanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AtanFunc.
    def exitAtanFunc(self, ctx:MathExprParser.AtanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SinhFunc.
    def enterSinhFunc(self, ctx:MathExprParser.SinhFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SinhFunc.
    def exitSinhFunc(self, ctx:MathExprParser.SinhFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CoshFunc.
    def enterCoshFunc(self, ctx:MathExprParser.CoshFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CoshFunc.
    def exitCoshFunc(self, ctx:MathExprParser.CoshFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TanhFunc.
    def enterTanhFunc(self, ctx:MathExprParser.TanhFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TanhFunc.
    def exitTanhFunc(self, ctx:MathExprParser.TanhFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AsinhFunc.
    def enterAsinhFunc(self, ctx:MathExprParser.AsinhFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AsinhFunc.
    def exitAsinhFunc(self, ctx:MathExprParser.AsinhFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AcoshFunc.
    def enterAcoshFunc(self, ctx:MathExprParser.AcoshFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AcoshFunc.
    def exitAcoshFunc(self, ctx:MathExprParser.AcoshFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AtanhFunc.
    def enterAtanhFunc(self, ctx:MathExprParser.AtanhFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AtanhFunc.
    def exitAtanhFunc(self, ctx:MathExprParser.AtanhFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AbsFunc.
    def enterAbsFunc(self, ctx:MathExprParser.AbsFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AbsFunc.
    def exitAbsFunc(self, ctx:MathExprParser.AbsFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SqrtFunc.
    def enterSqrtFunc(self, ctx:MathExprParser.SqrtFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SqrtFunc.
    def exitSqrtFunc(self, ctx:MathExprParser.SqrtFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LnFunc.
    def enterLnFunc(self, ctx:MathExprParser.LnFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LnFunc.
    def exitLnFunc(self, ctx:MathExprParser.LnFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogFunc.
    def enterLogFunc(self, ctx:MathExprParser.LogFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogFunc.
    def exitLogFunc(self, ctx:MathExprParser.LogFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Log2Func.
    def enterLog2Func(self, ctx:MathExprParser.Log2FuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Log2Func.
    def exitLog2Func(self, ctx:MathExprParser.Log2FuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ExpFunc.
    def enterExpFunc(self, ctx:MathExprParser.ExpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ExpFunc.
    def exitExpFunc(self, ctx:MathExprParser.ExpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Log1pFunc.
    def enterLog1pFunc(self, ctx:MathExprParser.Log1pFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Log1pFunc.
    def exitLog1pFunc(self, ctx:MathExprParser.Log1pFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Expm1Func.
    def enterExpm1Func(self, ctx:MathExprParser.Expm1FuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Expm1Func.
    def exitExpm1Func(self, ctx:MathExprParser.Expm1FuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SincFunc.
    def enterSincFunc(self, ctx:MathExprParser.SincFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SincFunc.
    def exitSincFunc(self, ctx:MathExprParser.SincFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CbrtFunc.
    def enterCbrtFunc(self, ctx:MathExprParser.CbrtFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CbrtFunc.
    def exitCbrtFunc(self, ctx:MathExprParser.CbrtFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ReciprocalFunc.
    def enterReciprocalFunc(self, ctx:MathExprParser.ReciprocalFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ReciprocalFunc.
    def exitReciprocalFunc(self, ctx:MathExprParser.ReciprocalFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IsnanFunc.
    def enterIsnanFunc(self, ctx:MathExprParser.IsnanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IsnanFunc.
    def exitIsnanFunc(self, ctx:MathExprParser.IsnanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IsinfFunc.
    def enterIsinfFunc(self, ctx:MathExprParser.IsinfFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IsinfFunc.
    def exitIsinfFunc(self, ctx:MathExprParser.IsinfFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IsfiniteFunc.
    def enterIsfiniteFunc(self, ctx:MathExprParser.IsfiniteFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IsfiniteFunc.
    def exitIsfiniteFunc(self, ctx:MathExprParser.IsfiniteFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TNormFunc.
    def enterTNormFunc(self, ctx:MathExprParser.TNormFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TNormFunc.
    def exitTNormFunc(self, ctx:MathExprParser.TNormFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FloorFunc.
    def enterFloorFunc(self, ctx:MathExprParser.FloorFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FloorFunc.
    def exitFloorFunc(self, ctx:MathExprParser.FloorFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CeilFunc.
    def enterCeilFunc(self, ctx:MathExprParser.CeilFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CeilFunc.
    def exitCeilFunc(self, ctx:MathExprParser.CeilFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RoundFunc.
    def enterRoundFunc(self, ctx:MathExprParser.RoundFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RoundFunc.
    def exitRoundFunc(self, ctx:MathExprParser.RoundFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GammaFunc.
    def enterGammaFunc(self, ctx:MathExprParser.GammaFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GammaFunc.
    def exitGammaFunc(self, ctx:MathExprParser.GammaFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#sigmoidFunc.
    def enterSigmoidFunc(self, ctx:MathExprParser.SigmoidFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#sigmoidFunc.
    def exitSigmoidFunc(self, ctx:MathExprParser.SigmoidFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#anglFunc.
    def enterAnglFunc(self, ctx:MathExprParser.AnglFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#anglFunc.
    def exitAnglFunc(self, ctx:MathExprParser.AnglFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ComplexFunc.
    def enterComplexFunc(self, ctx:MathExprParser.ComplexFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ComplexFunc.
    def exitComplexFunc(self, ctx:MathExprParser.ComplexFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PolarFunc.
    def enterPolarFunc(self, ctx:MathExprParser.PolarFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PolarFunc.
    def exitPolarFunc(self, ctx:MathExprParser.PolarFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RealFunc.
    def enterRealFunc(self, ctx:MathExprParser.RealFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RealFunc.
    def exitRealFunc(self, ctx:MathExprParser.RealFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ImagFunc.
    def enterImagFunc(self, ctx:MathExprParser.ImagFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ImagFunc.
    def exitImagFunc(self, ctx:MathExprParser.ImagFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ConjFunc.
    def enterConjFunc(self, ctx:MathExprParser.ConjFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ConjFunc.
    def exitConjFunc(self, ctx:MathExprParser.ConjFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#printFunc.
    def enterPrintFunc(self, ctx:MathExprParser.PrintFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#printFunc.
    def exitPrintFunc(self, ctx:MathExprParser.PrintFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FractFunc.
    def enterFractFunc(self, ctx:MathExprParser.FractFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FractFunc.
    def exitFractFunc(self, ctx:MathExprParser.FractFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ReluFunc.
    def enterReluFunc(self, ctx:MathExprParser.ReluFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ReluFunc.
    def exitReluFunc(self, ctx:MathExprParser.ReluFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SoftsignFunc.
    def enterSoftsignFunc(self, ctx:MathExprParser.SoftsignFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SoftsignFunc.
    def exitSoftsignFunc(self, ctx:MathExprParser.SoftsignFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SoftplusFunc.
    def enterSoftplusFunc(self, ctx:MathExprParser.SoftplusFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SoftplusFunc.
    def exitSoftplusFunc(self, ctx:MathExprParser.SoftplusFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GeluFunc.
    def enterGeluFunc(self, ctx:MathExprParser.GeluFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GeluFunc.
    def exitGeluFunc(self, ctx:MathExprParser.GeluFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SiluFunc.
    def enterSiluFunc(self, ctx:MathExprParser.SiluFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SiluFunc.
    def exitSiluFunc(self, ctx:MathExprParser.SiluFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SignFunc.
    def enterSignFunc(self, ctx:MathExprParser.SignFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SignFunc.
    def exitSignFunc(self, ctx:MathExprParser.SignFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DegreesFunc.
    def enterDegreesFunc(self, ctx:MathExprParser.DegreesFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DegreesFunc.
    def exitDegreesFunc(self, ctx:MathExprParser.DegreesFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RadiansFunc.
    def enterRadiansFunc(self, ctx:MathExprParser.RadiansFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RadiansFunc.
    def exitRadiansFunc(self, ctx:MathExprParser.RadiansFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogicalNotFunc.
    def enterLogicalNotFunc(self, ctx:MathExprParser.LogicalNotFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogicalNotFunc.
    def exitLogicalNotFunc(self, ctx:MathExprParser.LogicalNotFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PrintShapeFunc.
    def enterPrintShapeFunc(self, ctx:MathExprParser.PrintShapeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PrintShapeFunc.
    def exitPrintShapeFunc(self, ctx:MathExprParser.PrintShapeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PinvFunc.
    def enterPinvFunc(self, ctx:MathExprParser.PinvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PinvFunc.
    def exitPinvFunc(self, ctx:MathExprParser.PinvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#InvFunc.
    def enterInvFunc(self, ctx:MathExprParser.InvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#InvFunc.
    def exitInvFunc(self, ctx:MathExprParser.InvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MatrixRankFunc.
    def enterMatrixRankFunc(self, ctx:MathExprParser.MatrixRankFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MatrixRankFunc.
    def exitMatrixRankFunc(self, ctx:MathExprParser.MatrixRankFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SumFunc.
    def enterSumFunc(self, ctx:MathExprParser.SumFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SumFunc.
    def exitSumFunc(self, ctx:MathExprParser.SumFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MeanFunc.
    def enterMeanFunc(self, ctx:MathExprParser.MeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MeanFunc.
    def exitMeanFunc(self, ctx:MathExprParser.MeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanMeanFunc.
    def enterNanMeanFunc(self, ctx:MathExprParser.NanMeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanMeanFunc.
    def exitNanMeanFunc(self, ctx:MathExprParser.NanMeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanSumFunc.
    def enterNanSumFunc(self, ctx:MathExprParser.NanSumFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanSumFunc.
    def exitNanSumFunc(self, ctx:MathExprParser.NanSumFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanMedianFunc.
    def enterNanMedianFunc(self, ctx:MathExprParser.NanMedianFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanMedianFunc.
    def exitNanMedianFunc(self, ctx:MathExprParser.NanMedianFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanMinFunc.
    def enterNanMinFunc(self, ctx:MathExprParser.NanMinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanMinFunc.
    def exitNanMinFunc(self, ctx:MathExprParser.NanMinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanMaxFunc.
    def enterNanMaxFunc(self, ctx:MathExprParser.NanMaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanMaxFunc.
    def exitNanMaxFunc(self, ctx:MathExprParser.NanMaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StdFunc.
    def enterStdFunc(self, ctx:MathExprParser.StdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StdFunc.
    def exitStdFunc(self, ctx:MathExprParser.StdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanStdFunc.
    def enterNanStdFunc(self, ctx:MathExprParser.NanStdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanStdFunc.
    def exitNanStdFunc(self, ctx:MathExprParser.NanStdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#VarFunc.
    def enterVarFunc(self, ctx:MathExprParser.VarFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#VarFunc.
    def exitVarFunc(self, ctx:MathExprParser.VarFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanVarFunc.
    def enterNanVarFunc(self, ctx:MathExprParser.NanVarFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanVarFunc.
    def exitNanVarFunc(self, ctx:MathExprParser.NanVarFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ProdFunc.
    def enterProdFunc(self, ctx:MathExprParser.ProdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ProdFunc.
    def exitProdFunc(self, ctx:MathExprParser.ProdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SortFunc.
    def enterSortFunc(self, ctx:MathExprParser.SortFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SortFunc.
    def exitSortFunc(self, ctx:MathExprParser.SortFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AnyFunc.
    def enterAnyFunc(self, ctx:MathExprParser.AnyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AnyFunc.
    def exitAnyFunc(self, ctx:MathExprParser.AnyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AllFunc.
    def enterAllFunc(self, ctx:MathExprParser.AllFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AllFunc.
    def exitAllFunc(self, ctx:MathExprParser.AllFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EdgeFunc.
    def enterEdgeFunc(self, ctx:MathExprParser.EdgeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EdgeFunc.
    def exitEdgeFunc(self, ctx:MathExprParser.EdgeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DistanceTransformFunc.
    def enterDistanceTransformFunc(self, ctx:MathExprParser.DistanceTransformFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DistanceTransformFunc.
    def exitDistanceTransformFunc(self, ctx:MathExprParser.DistanceTransformFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GrayscaleFunc.
    def enterGrayscaleFunc(self, ctx:MathExprParser.GrayscaleFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GrayscaleFunc.
    def exitGrayscaleFunc(self, ctx:MathExprParser.GrayscaleFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MedianFunc.
    def enterMedianFunc(self, ctx:MathExprParser.MedianFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MedianFunc.
    def exitMedianFunc(self, ctx:MathExprParser.MedianFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MadFunc.
    def enterMadFunc(self, ctx:MathExprParser.MadFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MadFunc.
    def exitMadFunc(self, ctx:MathExprParser.MadFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TrimmedMeanFunc.
    def enterTrimmedMeanFunc(self, ctx:MathExprParser.TrimmedMeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TrimmedMeanFunc.
    def exitTrimmedMeanFunc(self, ctx:MathExprParser.TrimmedMeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ModeFunc.
    def enterModeFunc(self, ctx:MathExprParser.ModeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ModeFunc.
    def exitModeFunc(self, ctx:MathExprParser.ModeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CumsumFunc.
    def enterCumsumFunc(self, ctx:MathExprParser.CumsumFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CumsumFunc.
    def exitCumsumFunc(self, ctx:MathExprParser.CumsumFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CountFunc.
    def enterCountFunc(self, ctx:MathExprParser.CountFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CountFunc.
    def exitCountFunc(self, ctx:MathExprParser.CountFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#KeysFunc.
    def enterKeysFunc(self, ctx:MathExprParser.KeysFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#KeysFunc.
    def exitKeysFunc(self, ctx:MathExprParser.KeysFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EnableTrackingFunc.
    def enterEnableTrackingFunc(self, ctx:MathExprParser.EnableTrackingFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EnableTrackingFunc.
    def exitEnableTrackingFunc(self, ctx:MathExprParser.EnableTrackingFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DisableTrackingFunc.
    def enterDisableTrackingFunc(self, ctx:MathExprParser.DisableTrackingFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DisableTrackingFunc.
    def exitDisableTrackingFunc(self, ctx:MathExprParser.DisableTrackingFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ResetTrackingFunc.
    def enterResetTrackingFunc(self, ctx:MathExprParser.ResetTrackingFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ResetTrackingFunc.
    def exitResetTrackingFunc(self, ctx:MathExprParser.ResetTrackingFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RepeatFunc.
    def enterRepeatFunc(self, ctx:MathExprParser.RepeatFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RepeatFunc.
    def exitRepeatFunc(self, ctx:MathExprParser.RepeatFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CumprodFunc.
    def enterCumprodFunc(self, ctx:MathExprParser.CumprodFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CumprodFunc.
    def exitCumprodFunc(self, ctx:MathExprParser.CumprodFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CummaxFunc.
    def enterCummaxFunc(self, ctx:MathExprParser.CummaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CummaxFunc.
    def exitCummaxFunc(self, ctx:MathExprParser.CummaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CumminFunc.
    def enterCumminFunc(self, ctx:MathExprParser.CumminFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CumminFunc.
    def exitCumminFunc(self, ctx:MathExprParser.CumminFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PopFunc.
    def enterPopFunc(self, ctx:MathExprParser.PopFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PopFunc.
    def exitPopFunc(self, ctx:MathExprParser.PopFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ClearFunc.
    def enterClearFunc(self, ctx:MathExprParser.ClearFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ClearFunc.
    def exitClearFunc(self, ctx:MathExprParser.ClearFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HasFunc.
    def enterHasFunc(self, ctx:MathExprParser.HasFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HasFunc.
    def exitHasFunc(self, ctx:MathExprParser.HasFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetFunc.
    def enterGetFunc(self, ctx:MathExprParser.GetFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetFunc.
    def exitGetFunc(self, ctx:MathExprParser.GetFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ArgsortFunc.
    def enterArgsortFunc(self, ctx:MathExprParser.ArgsortFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ArgsortFunc.
    def exitArgsortFunc(self, ctx:MathExprParser.ArgsortFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ArgminFunc.
    def enterArgminFunc(self, ctx:MathExprParser.ArgminFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ArgminFunc.
    def exitArgminFunc(self, ctx:MathExprParser.ArgminFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ArgmaxFunc.
    def enterArgmaxFunc(self, ctx:MathExprParser.ArgmaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ArgmaxFunc.
    def exitArgmaxFunc(self, ctx:MathExprParser.ArgmaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SoftmaxFunc.
    def enterSoftmaxFunc(self, ctx:MathExprParser.SoftmaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SoftmaxFunc.
    def exitSoftmaxFunc(self, ctx:MathExprParser.SoftmaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedSoftmaxFunc.
    def enterMaskedSoftmaxFunc(self, ctx:MathExprParser.MaskedSoftmaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedSoftmaxFunc.
    def exitMaskedSoftmaxFunc(self, ctx:MathExprParser.MaskedSoftmaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SoftminFunc.
    def enterSoftminFunc(self, ctx:MathExprParser.SoftminFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SoftminFunc.
    def exitSoftminFunc(self, ctx:MathExprParser.SoftminFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ErfFunc.
    def enterErfFunc(self, ctx:MathExprParser.ErfFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ErfFunc.
    def exitErfFunc(self, ctx:MathExprParser.ErfFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ErfcFunc.
    def enterErfcFunc(self, ctx:MathExprParser.ErfcFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ErfcFunc.
    def exitErfcFunc(self, ctx:MathExprParser.ErfcFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ErfinvFunc.
    def enterErfinvFunc(self, ctx:MathExprParser.ErfinvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ErfinvFunc.
    def exitErfinvFunc(self, ctx:MathExprParser.ErfinvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#UniqueFunc.
    def enterUniqueFunc(self, ctx:MathExprParser.UniqueFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#UniqueFunc.
    def exitUniqueFunc(self, ctx:MathExprParser.UniqueFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlattenFunc.
    def enterFlattenFunc(self, ctx:MathExprParser.FlattenFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlattenFunc.
    def exitFlattenFunc(self, ctx:MathExprParser.FlattenFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MotionMaskFunc.
    def enterMotionMaskFunc(self, ctx:MathExprParser.MotionMaskFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MotionMaskFunc.
    def exitMotionMaskFunc(self, ctx:MathExprParser.MotionMaskFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlowToImageFunc.
    def enterFlowToImageFunc(self, ctx:MathExprParser.FlowToImageFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlowToImageFunc.
    def exitFlowToImageFunc(self, ctx:MathExprParser.FlowToImageFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BitNotFunc.
    def enterBitNotFunc(self, ctx:MathExprParser.BitNotFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BitNotFunc.
    def exitBitNotFunc(self, ctx:MathExprParser.BitNotFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BitCountFunc.
    def enterBitCountFunc(self, ctx:MathExprParser.BitCountFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BitCountFunc.
    def exitBitCountFunc(self, ctx:MathExprParser.BitCountFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ShapeFunc.
    def enterShapeFunc(self, ctx:MathExprParser.ShapeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ShapeFunc.
    def exitShapeFunc(self, ctx:MathExprParser.ShapeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#UpperFunc.
    def enterUpperFunc(self, ctx:MathExprParser.UpperFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#UpperFunc.
    def exitUpperFunc(self, ctx:MathExprParser.UpperFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LowerFunc.
    def enterLowerFunc(self, ctx:MathExprParser.LowerFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LowerFunc.
    def exitLowerFunc(self, ctx:MathExprParser.LowerFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TrimFunc.
    def enterTrimFunc(self, ctx:MathExprParser.TrimFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TrimFunc.
    def exitTrimFunc(self, ctx:MathExprParser.TrimFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EntropyFunc.
    def enterEntropyFunc(self, ctx:MathExprParser.EntropyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EntropyFunc.
    def exitEntropyFunc(self, ctx:MathExprParser.EntropyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SfftFunc.
    def enterSfftFunc(self, ctx:MathExprParser.SfftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SfftFunc.
    def exitSfftFunc(self, ctx:MathExprParser.SfftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StftFunc.
    def enterStftFunc(self, ctx:MathExprParser.StftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StftFunc.
    def exitStftFunc(self, ctx:MathExprParser.StftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IstftFunc.
    def enterIstftFunc(self, ctx:MathExprParser.IstftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IstftFunc.
    def exitIstftFunc(self, ctx:MathExprParser.IstftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DilateFunc.
    def enterDilateFunc(self, ctx:MathExprParser.DilateFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DilateFunc.
    def exitDilateFunc(self, ctx:MathExprParser.DilateFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ErodeFunc.
    def enterErodeFunc(self, ctx:MathExprParser.ErodeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ErodeFunc.
    def exitErodeFunc(self, ctx:MathExprParser.ErodeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MorphOpenFunc.
    def enterMorphOpenFunc(self, ctx:MathExprParser.MorphOpenFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MorphOpenFunc.
    def exitMorphOpenFunc(self, ctx:MathExprParser.MorphOpenFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MorphCloseFunc.
    def enterMorphCloseFunc(self, ctx:MathExprParser.MorphCloseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MorphCloseFunc.
    def exitMorphCloseFunc(self, ctx:MathExprParser.MorphCloseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IntFunc.
    def enterIntFunc(self, ctx:MathExprParser.IntFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IntFunc.
    def exitIntFunc(self, ctx:MathExprParser.IntFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FloatFunc.
    def enterFloatFunc(self, ctx:MathExprParser.FloatFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FloatFunc.
    def exitFloatFunc(self, ctx:MathExprParser.FloatFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlowMagFunc.
    def enterFlowMagFunc(self, ctx:MathExprParser.FlowMagFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlowMagFunc.
    def exitFlowMagFunc(self, ctx:MathExprParser.FlowMagFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlowAngFunc.
    def enterFlowAngFunc(self, ctx:MathExprParser.FlowAngFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlowAngFunc.
    def exitFlowAngFunc(self, ctx:MathExprParser.FlowAngFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AsNestedFunc.
    def enterAsNestedFunc(self, ctx:MathExprParser.AsNestedFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AsNestedFunc.
    def exitAsNestedFunc(self, ctx:MathExprParser.AsNestedFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SvdFunc.
    def enterSvdFunc(self, ctx:MathExprParser.SvdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SvdFunc.
    def exitSvdFunc(self, ctx:MathExprParser.SvdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PowFunc.
    def enterPowFunc(self, ctx:MathExprParser.PowFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PowFunc.
    def exitPowFunc(self, ctx:MathExprParser.PowFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Atan2Func.
    def enterAtan2Func(self, ctx:MathExprParser.Atan2FuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Atan2Func.
    def exitAtan2Func(self, ctx:MathExprParser.Atan2FuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HypotFunc.
    def enterHypotFunc(self, ctx:MathExprParser.HypotFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HypotFunc.
    def exitHypotFunc(self, ctx:MathExprParser.HypotFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogaddexpFunc.
    def enterLogaddexpFunc(self, ctx:MathExprParser.LogaddexpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogaddexpFunc.
    def exitLogaddexpFunc(self, ctx:MathExprParser.LogaddexpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogicalAndFunc.
    def enterLogicalAndFunc(self, ctx:MathExprParser.LogicalAndFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogicalAndFunc.
    def exitLogicalAndFunc(self, ctx:MathExprParser.LogicalAndFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogicalOrFunc.
    def enterLogicalOrFunc(self, ctx:MathExprParser.LogicalOrFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogicalOrFunc.
    def exitLogicalOrFunc(self, ctx:MathExprParser.LogicalOrFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IscloseFunc.
    def enterIscloseFunc(self, ctx:MathExprParser.IscloseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IscloseFunc.
    def exitIscloseFunc(self, ctx:MathExprParser.IscloseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AllcloseFunc.
    def enterAllcloseFunc(self, ctx:MathExprParser.AllcloseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AllcloseFunc.
    def exitAllcloseFunc(self, ctx:MathExprParser.AllcloseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TMinFunc.
    def enterTMinFunc(self, ctx:MathExprParser.TMinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TMinFunc.
    def exitTMinFunc(self, ctx:MathExprParser.TMinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TMaxFunc.
    def enterTMaxFunc(self, ctx:MathExprParser.TMaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TMaxFunc.
    def exitTMaxFunc(self, ctx:MathExprParser.TMaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SNormFunc.
    def enterSNormFunc(self, ctx:MathExprParser.SNormFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SNormFunc.
    def exitSNormFunc(self, ctx:MathExprParser.SNormFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StepFunc.
    def enterStepFunc(self, ctx:MathExprParser.StepFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StepFunc.
    def exitStepFunc(self, ctx:MathExprParser.StepFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TopkFunc.
    def enterTopkFunc(self, ctx:MathExprParser.TopkFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TopkFunc.
    def exitTopkFunc(self, ctx:MathExprParser.TopkFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BotkFunc.
    def enterBotkFunc(self, ctx:MathExprParser.BotkFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BotkFunc.
    def exitBotkFunc(self, ctx:MathExprParser.BotkFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#QuartileFunc.
    def enterQuartileFunc(self, ctx:MathExprParser.QuartileFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#QuartileFunc.
    def exitQuartileFunc(self, ctx:MathExprParser.QuartileFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PercentileFunc.
    def enterPercentileFunc(self, ctx:MathExprParser.PercentileFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PercentileFunc.
    def exitPercentileFunc(self, ctx:MathExprParser.PercentileFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#QuantileFunc.
    def enterQuantileFunc(self, ctx:MathExprParser.QuantileFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#QuantileFunc.
    def exitQuantileFunc(self, ctx:MathExprParser.QuantileFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NanQuantileFunc.
    def enterNanQuantileFunc(self, ctx:MathExprParser.NanQuantileFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NanQuantileFunc.
    def exitNanQuantileFunc(self, ctx:MathExprParser.NanQuantileFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DotFunc.
    def enterDotFunc(self, ctx:MathExprParser.DotFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DotFunc.
    def exitDotFunc(self, ctx:MathExprParser.DotFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#OuterFunc.
    def enterOuterFunc(self, ctx:MathExprParser.OuterFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#OuterFunc.
    def exitOuterFunc(self, ctx:MathExprParser.OuterFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CossimFunc.
    def enterCossimFunc(self, ctx:MathExprParser.CossimFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CossimFunc.
    def exitCossimFunc(self, ctx:MathExprParser.CossimFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StartswithFunc.
    def enterStartswithFunc(self, ctx:MathExprParser.StartswithFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StartswithFunc.
    def exitStartswithFunc(self, ctx:MathExprParser.StartswithFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EndswithFunc.
    def enterEndswithFunc(self, ctx:MathExprParser.EndswithFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EndswithFunc.
    def exitEndswithFunc(self, ctx:MathExprParser.EndswithFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogsumexpFunc.
    def enterLogsumexpFunc(self, ctx:MathExprParser.LogsumexpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogsumexpFunc.
    def exitLogsumexpFunc(self, ctx:MathExprParser.LogsumexpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RfftFunc.
    def enterRfftFunc(self, ctx:MathExprParser.RfftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RfftFunc.
    def exitRfftFunc(self, ctx:MathExprParser.RfftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TraceFunc.
    def enterTraceFunc(self, ctx:MathExprParser.TraceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TraceFunc.
    def exitTraceFunc(self, ctx:MathExprParser.TraceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DetFunc.
    def enterDetFunc(self, ctx:MathExprParser.DetFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DetFunc.
    def exitDetFunc(self, ctx:MathExprParser.DetFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlipFunc.
    def enterFlipFunc(self, ctx:MathExprParser.FlipFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlipFunc.
    def exitFlipFunc(self, ctx:MathExprParser.FlipFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CovFunc.
    def enterCovFunc(self, ctx:MathExprParser.CovFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CovFunc.
    def exitCovFunc(self, ctx:MathExprParser.CovFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CorrFunc.
    def enterCorrFunc(self, ctx:MathExprParser.CorrFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CorrFunc.
    def exitCorrFunc(self, ctx:MathExprParser.CorrFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AppendFunc.
    def enterAppendFunc(self, ctx:MathExprParser.AppendFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AppendFunc.
    def exitAppendFunc(self, ctx:MathExprParser.AppendFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AddKeyFunc.
    def enterAddKeyFunc(self, ctx:MathExprParser.AddKeyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AddKeyFunc.
    def exitAddKeyFunc(self, ctx:MathExprParser.AddKeyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PermuteFunc.
    def enterPermuteFunc(self, ctx:MathExprParser.PermuteFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PermuteFunc.
    def exitPermuteFunc(self, ctx:MathExprParser.PermuteFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GaussianFunc.
    def enterGaussianFunc(self, ctx:MathExprParser.GaussianFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GaussianFunc.
    def exitGaussianFunc(self, ctx:MathExprParser.GaussianFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GaussianFilterFunc.
    def enterGaussianFilterFunc(self, ctx:MathExprParser.GaussianFilterFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GaussianFilterFunc.
    def exitGaussianFilterFunc(self, ctx:MathExprParser.GaussianFilterFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HighpassFunc.
    def enterHighpassFunc(self, ctx:MathExprParser.HighpassFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HighpassFunc.
    def exitHighpassFunc(self, ctx:MathExprParser.HighpassFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#UnsharpMaskFunc.
    def enterUnsharpMaskFunc(self, ctx:MathExprParser.UnsharpMaskFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#UnsharpMaskFunc.
    def exitUnsharpMaskFunc(self, ctx:MathExprParser.UnsharpMaskFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LocalContrastFunc.
    def enterLocalContrastFunc(self, ctx:MathExprParser.LocalContrastFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LocalContrastFunc.
    def exitLocalContrastFunc(self, ctx:MathExprParser.LocalContrastFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TopkIndFunc.
    def enterTopkIndFunc(self, ctx:MathExprParser.TopkIndFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TopkIndFunc.
    def exitTopkIndFunc(self, ctx:MathExprParser.TopkIndFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BotkIndFunc.
    def enterBotkIndFunc(self, ctx:MathExprParser.BotkIndFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BotkIndFunc.
    def exitBotkIndFunc(self, ctx:MathExprParser.BotkIndFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BatchShuffleFunc.
    def enterBatchShuffleFunc(self, ctx:MathExprParser.BatchShuffleFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BatchShuffleFunc.
    def exitBatchShuffleFunc(self, ctx:MathExprParser.BatchShuffleFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PushFunc.
    def enterPushFunc(self, ctx:MathExprParser.PushFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PushFunc.
    def exitPushFunc(self, ctx:MathExprParser.PushFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetValueFunc.
    def enterGetValueFunc(self, ctx:MathExprParser.GetValueFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetValueFunc.
    def exitGetValueFunc(self, ctx:MathExprParser.GetValueFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EmptyTensorFunc.
    def enterEmptyTensorFunc(self, ctx:MathExprParser.EmptyTensorFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EmptyTensorFunc.
    def exitEmptyTensorFunc(self, ctx:MathExprParser.EmptyTensorFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ZerosFunc.
    def enterZerosFunc(self, ctx:MathExprParser.ZerosFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ZerosFunc.
    def exitZerosFunc(self, ctx:MathExprParser.ZerosFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#OnesFunc.
    def enterOnesFunc(self, ctx:MathExprParser.OnesFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#OnesFunc.
    def exitOnesFunc(self, ctx:MathExprParser.OnesFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EyeFunc.
    def enterEyeFunc(self, ctx:MathExprParser.EyeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EyeFunc.
    def exitEyeFunc(self, ctx:MathExprParser.EyeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#OneHotFunc.
    def enterOneHotFunc(self, ctx:MathExprParser.OneHotFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#OneHotFunc.
    def exitOneHotFunc(self, ctx:MathExprParser.OneHotFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MseFunc.
    def enterMseFunc(self, ctx:MathExprParser.MseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MseFunc.
    def exitMseFunc(self, ctx:MathExprParser.MseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaeFunc.
    def enterMaeFunc(self, ctx:MathExprParser.MaeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaeFunc.
    def exitMaeFunc(self, ctx:MathExprParser.MaeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PsnrFunc.
    def enterPsnrFunc(self, ctx:MathExprParser.PsnrFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PsnrFunc.
    def exitPsnrFunc(self, ctx:MathExprParser.PsnrFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#WeightedMeanFunc.
    def enterWeightedMeanFunc(self, ctx:MathExprParser.WeightedMeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#WeightedMeanFunc.
    def exitWeightedMeanFunc(self, ctx:MathExprParser.WeightedMeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HuberLossFunc.
    def enterHuberLossFunc(self, ctx:MathExprParser.HuberLossFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HuberLossFunc.
    def exitHuberLossFunc(self, ctx:MathExprParser.HuberLossFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CrossEntropyFunc.
    def enterCrossEntropyFunc(self, ctx:MathExprParser.CrossEntropyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CrossEntropyFunc.
    def exitCrossEntropyFunc(self, ctx:MathExprParser.CrossEntropyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LeakyReluFunc.
    def enterLeakyReluFunc(self, ctx:MathExprParser.LeakyReluFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LeakyReluFunc.
    def exitLeakyReluFunc(self, ctx:MathExprParser.LeakyReluFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PadFunc.
    def enterPadFunc(self, ctx:MathExprParser.PadFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PadFunc.
    def exitPadFunc(self, ctx:MathExprParser.PadFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CrossFunc.
    def enterCrossFunc(self, ctx:MathExprParser.CrossFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CrossFunc.
    def exitCrossFunc(self, ctx:MathExprParser.CrossFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MatmulFunc.
    def enterMatmulFunc(self, ctx:MathExprParser.MatmulFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MatmulFunc.
    def exitMatmulFunc(self, ctx:MathExprParser.MatmulFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SolveFunc.
    def enterSolveFunc(self, ctx:MathExprParser.SolveFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SolveFunc.
    def exitSolveFunc(self, ctx:MathExprParser.SolveFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FlowApplyFunc.
    def enterFlowApplyFunc(self, ctx:MathExprParser.FlowApplyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FlowApplyFunc.
    def exitFlowApplyFunc(self, ctx:MathExprParser.FlowApplyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ResizeFlowFunc.
    def enterResizeFlowFunc(self, ctx:MathExprParser.ResizeFlowFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ResizeFlowFunc.
    def exitResizeFlowFunc(self, ctx:MathExprParser.ResizeFlowFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RifeFunc.
    def enterRifeFunc(self, ctx:MathExprParser.RifeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RifeFunc.
    def exitRifeFunc(self, ctx:MathExprParser.RifeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BitAndFunc.
    def enterBitAndFunc(self, ctx:MathExprParser.BitAndFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BitAndFunc.
    def exitBitAndFunc(self, ctx:MathExprParser.BitAndFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BitXorFunc.
    def enterBitXorFunc(self, ctx:MathExprParser.BitXorFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BitXorFunc.
    def exitBitXorFunc(self, ctx:MathExprParser.BitXorFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BitOrFunc.
    def enterBitOrFunc(self, ctx:MathExprParser.BitOrFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BitOrFunc.
    def exitBitOrFunc(self, ctx:MathExprParser.BitOrFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SplitFunc.
    def enterSplitFunc(self, ctx:MathExprParser.SplitFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SplitFunc.
    def exitSplitFunc(self, ctx:MathExprParser.SplitFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#JoinFunc.
    def enterJoinFunc(self, ctx:MathExprParser.JoinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#JoinFunc.
    def exitJoinFunc(self, ctx:MathExprParser.JoinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SubstringFunc.
    def enterSubstringFunc(self, ctx:MathExprParser.SubstringFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SubstringFunc.
    def exitSubstringFunc(self, ctx:MathExprParser.SubstringFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FindFunc.
    def enterFindFunc(self, ctx:MathExprParser.FindFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FindFunc.
    def exitFindFunc(self, ctx:MathExprParser.FindFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ReplaceFunc.
    def enterReplaceFunc(self, ctx:MathExprParser.ReplaceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ReplaceFunc.
    def exitReplaceFunc(self, ctx:MathExprParser.ReplaceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RegexSearchFunc.
    def enterRegexSearchFunc(self, ctx:MathExprParser.RegexSearchFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RegexSearchFunc.
    def exitRegexSearchFunc(self, ctx:MathExprParser.RegexSearchFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RegexReplaceFunc.
    def enterRegexReplaceFunc(self, ctx:MathExprParser.RegexReplaceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RegexReplaceFunc.
    def exitRegexReplaceFunc(self, ctx:MathExprParser.RegexReplaceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ToJsonFunc.
    def enterToJsonFunc(self, ctx:MathExprParser.ToJsonFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ToJsonFunc.
    def exitToJsonFunc(self, ctx:MathExprParser.ToJsonFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FromJsonFunc.
    def enterFromJsonFunc(self, ctx:MathExprParser.FromJsonFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FromJsonFunc.
    def exitFromJsonFunc(self, ctx:MathExprParser.FromJsonFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FormatFunc.
    def enterFormatFunc(self, ctx:MathExprParser.FormatFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FormatFunc.
    def exitFormatFunc(self, ctx:MathExprParser.FormatFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Int_to_rgbFunc.
    def enterInt_to_rgbFunc(self, ctx:MathExprParser.Int_to_rgbFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Int_to_rgbFunc.
    def exitInt_to_rgbFunc(self, ctx:MathExprParser.Int_to_rgbFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Rgb_to_intFunc.
    def enterRgb_to_intFunc(self, ctx:MathExprParser.Rgb_to_intFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Rgb_to_intFunc.
    def exitRgb_to_intFunc(self, ctx:MathExprParser.Rgb_to_intFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#InterpolateLinearFunc.
    def enterInterpolateLinearFunc(self, ctx:MathExprParser.InterpolateLinearFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#InterpolateLinearFunc.
    def exitInterpolateLinearFunc(self, ctx:MathExprParser.InterpolateLinearFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#InterpolateAreaFunc.
    def enterInterpolateAreaFunc(self, ctx:MathExprParser.InterpolateAreaFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#InterpolateAreaFunc.
    def exitInterpolateAreaFunc(self, ctx:MathExprParser.InterpolateAreaFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#InterpolateNearestExactFunc.
    def enterInterpolateNearestExactFunc(self, ctx:MathExprParser.InterpolateNearestExactFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#InterpolateNearestExactFunc.
    def exitInterpolateNearestExactFunc(self, ctx:MathExprParser.InterpolateNearestExactFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RemoveKeyFunc.
    def enterRemoveKeyFunc(self, ctx:MathExprParser.RemoveKeyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RemoveKeyFunc.
    def exitRemoveKeyFunc(self, ctx:MathExprParser.RemoveKeyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ClampFunc.
    def enterClampFunc(self, ctx:MathExprParser.ClampFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ClampFunc.
    def exitClampFunc(self, ctx:MathExprParser.ClampFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LerpFunc.
    def enterLerpFunc(self, ctx:MathExprParser.LerpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LerpFunc.
    def exitLerpFunc(self, ctx:MathExprParser.LerpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SmoothstepFunc.
    def enterSmoothstepFunc(self, ctx:MathExprParser.SmoothstepFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SmoothstepFunc.
    def exitSmoothstepFunc(self, ctx:MathExprParser.SmoothstepFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TransposeFunc.
    def enterTransposeFunc(self, ctx:MathExprParser.TransposeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TransposeFunc.
    def exitTransposeFunc(self, ctx:MathExprParser.TransposeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RangeFunc.
    def enterRangeFunc(self, ctx:MathExprParser.RangeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RangeFunc.
    def exitRangeFunc(self, ctx:MathExprParser.RangeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MomentFunc.
    def enterMomentFunc(self, ctx:MathExprParser.MomentFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MomentFunc.
    def exitMomentFunc(self, ctx:MathExprParser.MomentFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CubicEaseFunc.
    def enterCubicEaseFunc(self, ctx:MathExprParser.CubicEaseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CubicEaseFunc.
    def exitCubicEaseFunc(self, ctx:MathExprParser.CubicEaseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ElasticEaseFunc.
    def enterElasticEaseFunc(self, ctx:MathExprParser.ElasticEaseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ElasticEaseFunc.
    def exitElasticEaseFunc(self, ctx:MathExprParser.ElasticEaseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SineEaseFunc.
    def enterSineEaseFunc(self, ctx:MathExprParser.SineEaseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SineEaseFunc.
    def exitSineEaseFunc(self, ctx:MathExprParser.SineEaseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SmootherstepFunc.
    def enterSmootherstepFunc(self, ctx:MathExprParser.SmootherstepFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SmootherstepFunc.
    def exitSmootherstepFunc(self, ctx:MathExprParser.SmootherstepFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CropFunc.
    def enterCropFunc(self, ctx:MathExprParser.CropFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CropFunc.
    def exitCropFunc(self, ctx:MathExprParser.CropFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SifftFunc.
    def enterSifftFunc(self, ctx:MathExprParser.SifftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SifftFunc.
    def exitSifftFunc(self, ctx:MathExprParser.SifftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#IrfftFunc.
    def enterIrfftFunc(self, ctx:MathExprParser.IrfftFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#IrfftFunc.
    def exitIrfftFunc(self, ctx:MathExprParser.IrfftFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#OverlayFunc.
    def enterOverlayFunc(self, ctx:MathExprParser.OverlayFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#OverlayFunc.
    def exitOverlayFunc(self, ctx:MathExprParser.OverlayFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BlendFunc.
    def enterBlendFunc(self, ctx:MathExprParser.BlendFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BlendFunc.
    def exitBlendFunc(self, ctx:MathExprParser.BlendFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#InterpFunc.
    def enterInterpFunc(self, ctx:MathExprParser.InterpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#InterpFunc.
    def exitInterpFunc(self, ctx:MathExprParser.InterpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SigmKarrasFunc.
    def enterSigmKarrasFunc(self, ctx:MathExprParser.SigmKarrasFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SigmKarrasFunc.
    def exitSigmKarrasFunc(self, ctx:MathExprParser.SigmKarrasFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SigmExponentialFunc.
    def enterSigmExponentialFunc(self, ctx:MathExprParser.SigmExponentialFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SigmExponentialFunc.
    def exitSigmExponentialFunc(self, ctx:MathExprParser.SigmExponentialFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SigmPolyexponentialFunc.
    def enterSigmPolyexponentialFunc(self, ctx:MathExprParser.SigmPolyexponentialFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SigmPolyexponentialFunc.
    def exitSigmPolyexponentialFunc(self, ctx:MathExprParser.SigmPolyexponentialFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SigmLaplaceFunc.
    def enterSigmLaplaceFunc(self, ctx:MathExprParser.SigmLaplaceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SigmLaplaceFunc.
    def exitSigmLaplaceFunc(self, ctx:MathExprParser.SigmLaplaceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LinspaceFunc.
    def enterLinspaceFunc(self, ctx:MathExprParser.LinspaceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LinspaceFunc.
    def exitLinspaceFunc(self, ctx:MathExprParser.LinspaceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RollFunc.
    def enterRollFunc(self, ctx:MathExprParser.RollFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RollFunc.
    def exitRollFunc(self, ctx:MathExprParser.RollFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RgbToOklabFunc.
    def enterRgbToOklabFunc(self, ctx:MathExprParser.RgbToOklabFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RgbToOklabFunc.
    def exitRgbToOklabFunc(self, ctx:MathExprParser.RgbToOklabFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RgbToCielabFunc.
    def enterRgbToCielabFunc(self, ctx:MathExprParser.RgbToCielabFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RgbToCielabFunc.
    def exitRgbToCielabFunc(self, ctx:MathExprParser.RgbToCielabFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LuminanceFunc.
    def enterLuminanceFunc(self, ctx:MathExprParser.LuminanceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LuminanceFunc.
    def exitLuminanceFunc(self, ctx:MathExprParser.LuminanceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RgbToHsvFunc.
    def enterRgbToHsvFunc(self, ctx:MathExprParser.RgbToHsvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RgbToHsvFunc.
    def exitRgbToHsvFunc(self, ctx:MathExprParser.RgbToHsvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HsvToRgbFunc.
    def enterHsvToRgbFunc(self, ctx:MathExprParser.HsvToRgbFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HsvToRgbFunc.
    def exitHsvToRgbFunc(self, ctx:MathExprParser.HsvToRgbFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HueRotateFunc.
    def enterHueRotateFunc(self, ctx:MathExprParser.HueRotateFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HueRotateFunc.
    def exitHueRotateFunc(self, ctx:MathExprParser.HueRotateFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SaturateFunc.
    def enterSaturateFunc(self, ctx:MathExprParser.SaturateFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SaturateFunc.
    def exitSaturateFunc(self, ctx:MathExprParser.SaturateFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#WhereFunc.
    def enterWhereFunc(self, ctx:MathExprParser.WhereFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#WhereFunc.
    def exitWhereFunc(self, ctx:MathExprParser.WhereFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#OklabToRgbFunc.
    def enterOklabToRgbFunc(self, ctx:MathExprParser.OklabToRgbFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#OklabToRgbFunc.
    def exitOklabToRgbFunc(self, ctx:MathExprParser.OklabToRgbFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CielabToRgbFunc.
    def enterCielabToRgbFunc(self, ctx:MathExprParser.CielabToRgbFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CielabToRgbFunc.
    def exitCielabToRgbFunc(self, ctx:MathExprParser.CielabToRgbFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TextImageFunc.
    def enterTextImageFunc(self, ctx:MathExprParser.TextImageFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TextImageFunc.
    def exitTextImageFunc(self, ctx:MathExprParser.TextImageFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CoordsFunc.
    def enterCoordsFunc(self, ctx:MathExprParser.CoordsFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CoordsFunc.
    def exitCoordsFunc(self, ctx:MathExprParser.CoordsFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GradientFunc.
    def enterGradientFunc(self, ctx:MathExprParser.GradientFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GradientFunc.
    def exitGradientFunc(self, ctx:MathExprParser.GradientFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveGeneratorFunc.
    def enterCurveGeneratorFunc(self, ctx:MathExprParser.CurveGeneratorFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveGeneratorFunc.
    def exitCurveGeneratorFunc(self, ctx:MathExprParser.CurveGeneratorFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HaltonFunc.
    def enterHaltonFunc(self, ctx:MathExprParser.HaltonFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HaltonFunc.
    def exitHaltonFunc(self, ctx:MathExprParser.HaltonFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GridPointsFunc.
    def enterGridPointsFunc(self, ctx:MathExprParser.GridPointsFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GridPointsFunc.
    def exitGridPointsFunc(self, ctx:MathExprParser.GridPointsFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#TransformPointsFunc.
    def enterTransformPointsFunc(self, ctx:MathExprParser.TransformPointsFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#TransformPointsFunc.
    def exitTransformPointsFunc(self, ctx:MathExprParser.TransformPointsFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RasterizePointsFunc.
    def enterRasterizePointsFunc(self, ctx:MathExprParser.RasterizePointsFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RasterizePointsFunc.
    def exitRasterizePointsFunc(self, ctx:MathExprParser.RasterizePointsFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ResampleCurveFunc.
    def enterResampleCurveFunc(self, ctx:MathExprParser.ResampleCurveFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ResampleCurveFunc.
    def exitResampleCurveFunc(self, ctx:MathExprParser.ResampleCurveFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BezierFunc.
    def enterBezierFunc(self, ctx:MathExprParser.BezierFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BezierFunc.
    def exitBezierFunc(self, ctx:MathExprParser.BezierFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveDistanceFunc.
    def enterCurveDistanceFunc(self, ctx:MathExprParser.CurveDistanceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveDistanceFunc.
    def exitCurveDistanceFunc(self, ctx:MathExprParser.CurveDistanceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveVectorFunc.
    def enterCurveVectorFunc(self, ctx:MathExprParser.CurveVectorFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveVectorFunc.
    def exitCurveVectorFunc(self, ctx:MathExprParser.CurveVectorFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveTangentFunc.
    def enterCurveTangentFunc(self, ctx:MathExprParser.CurveTangentFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveTangentFunc.
    def exitCurveTangentFunc(self, ctx:MathExprParser.CurveTangentFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveParameterFunc.
    def enterCurveParameterFunc(self, ctx:MathExprParser.CurveParameterFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveParameterFunc.
    def exitCurveParameterFunc(self, ctx:MathExprParser.CurveParameterFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveNormalFunc.
    def enterCurveNormalFunc(self, ctx:MathExprParser.CurveNormalFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveNormalFunc.
    def exitCurveNormalFunc(self, ctx:MathExprParser.CurveNormalFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PolygonDistanceFunc.
    def enterPolygonDistanceFunc(self, ctx:MathExprParser.PolygonDistanceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PolygonDistanceFunc.
    def exitPolygonDistanceFunc(self, ctx:MathExprParser.PolygonDistanceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveNearestFunc.
    def enterCurveNearestFunc(self, ctx:MathExprParser.CurveNearestFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveNearestFunc.
    def exitCurveNearestFunc(self, ctx:MathExprParser.CurveNearestFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CurveLengthFunc.
    def enterCurveLengthFunc(self, ctx:MathExprParser.CurveLengthFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CurveLengthFunc.
    def exitCurveLengthFunc(self, ctx:MathExprParser.CurveLengthFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CatmullRomFunc.
    def enterCatmullRomFunc(self, ctx:MathExprParser.CatmullRomFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CatmullRomFunc.
    def exitCatmullRomFunc(self, ctx:MathExprParser.CatmullRomFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GatherFunc.
    def enterGatherFunc(self, ctx:MathExprParser.GatherFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GatherFunc.
    def exitGatherFunc(self, ctx:MathExprParser.GatherFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ScatterFunc.
    def enterScatterFunc(self, ctx:MathExprParser.ScatterFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ScatterFunc.
    def exitScatterFunc(self, ctx:MathExprParser.ScatterFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ScatterAddFunc.
    def enterScatterAddFunc(self, ctx:MathExprParser.ScatterAddFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ScatterAddFunc.
    def exitScatterAddFunc(self, ctx:MathExprParser.ScatterAddFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SwapFunc.
    def enterSwapFunc(self, ctx:MathExprParser.SwapFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SwapFunc.
    def exitSwapFunc(self, ctx:MathExprParser.SwapFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NvlFunc.
    def enterNvlFunc(self, ctx:MathExprParser.NvlFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NvlFunc.
    def exitNvlFunc(self, ctx:MathExprParser.NvlFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogspaceFunc.
    def enterLogspaceFunc(self, ctx:MathExprParser.LogspaceFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogspaceFunc.
    def exitLogspaceFunc(self, ctx:MathExprParser.LogspaceFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DistFunc.
    def enterDistFunc(self, ctx:MathExprParser.DistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DistFunc.
    def exitDistFunc(self, ctx:MathExprParser.DistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#HistogramFunc.
    def enterHistogramFunc(self, ctx:MathExprParser.HistogramFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#HistogramFunc.
    def exitHistogramFunc(self, ctx:MathExprParser.HistogramFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RemapFunc.
    def enterRemapFunc(self, ctx:MathExprParser.RemapFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RemapFunc.
    def exitRemapFunc(self, ctx:MathExprParser.RemapFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DiagonalMatrixFunc.
    def enterDiagonalMatrixFunc(self, ctx:MathExprParser.DiagonalMatrixFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DiagonalMatrixFunc.
    def exitDiagonalMatrixFunc(self, ctx:MathExprParser.DiagonalMatrixFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NormFunc.
    def enterNormFunc(self, ctx:MathExprParser.NormFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NormFunc.
    def exitNormFunc(self, ctx:MathExprParser.NormFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SlerpFunc.
    def enterSlerpFunc(self, ctx:MathExprParser.SlerpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SlerpFunc.
    def exitSlerpFunc(self, ctx:MathExprParser.SlerpFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NormalizeFunc.
    def enterNormalizeFunc(self, ctx:MathExprParser.NormalizeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NormalizeFunc.
    def exitNormalizeFunc(self, ctx:MathExprParser.NormalizeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PeakNormalizeFunc.
    def enterPeakNormalizeFunc(self, ctx:MathExprParser.PeakNormalizeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PeakNormalizeFunc.
    def exitPeakNormalizeFunc(self, ctx:MathExprParser.PeakNormalizeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RmsNormalizeFunc.
    def enterRmsNormalizeFunc(self, ctx:MathExprParser.RmsNormalizeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RmsNormalizeFunc.
    def exitRmsNormalizeFunc(self, ctx:MathExprParser.RmsNormalizeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#WindowFunc.
    def enterWindowFunc(self, ctx:MathExprParser.WindowFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#WindowFunc.
    def exitWindowFunc(self, ctx:MathExprParser.WindowFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingMeanFunc.
    def enterMovingMeanFunc(self, ctx:MathExprParser.MovingMeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingMeanFunc.
    def exitMovingMeanFunc(self, ctx:MathExprParser.MovingMeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingMedianFunc.
    def enterMovingMedianFunc(self, ctx:MathExprParser.MovingMedianFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingMedianFunc.
    def exitMovingMedianFunc(self, ctx:MathExprParser.MovingMedianFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingSumFunc.
    def enterMovingSumFunc(self, ctx:MathExprParser.MovingSumFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingSumFunc.
    def exitMovingSumFunc(self, ctx:MathExprParser.MovingSumFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingStdFunc.
    def enterMovingStdFunc(self, ctx:MathExprParser.MovingStdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingStdFunc.
    def exitMovingStdFunc(self, ctx:MathExprParser.MovingStdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingMinFunc.
    def enterMovingMinFunc(self, ctx:MathExprParser.MovingMinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingMinFunc.
    def exitMovingMinFunc(self, ctx:MathExprParser.MovingMinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MovingMaxFunc.
    def enterMovingMaxFunc(self, ctx:MathExprParser.MovingMaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MovingMaxFunc.
    def exitMovingMaxFunc(self, ctx:MathExprParser.MovingMaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ResampleFunc.
    def enterResampleFunc(self, ctx:MathExprParser.ResampleFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ResampleFunc.
    def exitResampleFunc(self, ctx:MathExprParser.ResampleFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#AlignFunc.
    def enterAlignFunc(self, ctx:MathExprParser.AlignFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#AlignFunc.
    def exitAlignFunc(self, ctx:MathExprParser.AlignFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedSumFunc.
    def enterMaskedSumFunc(self, ctx:MathExprParser.MaskedSumFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedSumFunc.
    def exitMaskedSumFunc(self, ctx:MathExprParser.MaskedSumFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedMeanFunc.
    def enterMaskedMeanFunc(self, ctx:MathExprParser.MaskedMeanFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedMeanFunc.
    def exitMaskedMeanFunc(self, ctx:MathExprParser.MaskedMeanFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedStdFunc.
    def enterMaskedStdFunc(self, ctx:MathExprParser.MaskedStdFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedStdFunc.
    def exitMaskedStdFunc(self, ctx:MathExprParser.MaskedStdFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedMinFunc.
    def enterMaskedMinFunc(self, ctx:MathExprParser.MaskedMinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedMinFunc.
    def exitMaskedMinFunc(self, ctx:MathExprParser.MaskedMinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedMaxFunc.
    def enterMaskedMaxFunc(self, ctx:MathExprParser.MaskedMaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedMaxFunc.
    def exitMaskedMaxFunc(self, ctx:MathExprParser.MaskedMaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MaskedNormalizeFunc.
    def enterMaskedNormalizeFunc(self, ctx:MathExprParser.MaskedNormalizeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MaskedNormalizeFunc.
    def exitMaskedNormalizeFunc(self, ctx:MathExprParser.MaskedNormalizeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#FadeFunc.
    def enterFadeFunc(self, ctx:MathExprParser.FadeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#FadeFunc.
    def exitFadeFunc(self, ctx:MathExprParser.FadeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GroupNormFunc.
    def enterGroupNormFunc(self, ctx:MathExprParser.GroupNormFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GroupNormFunc.
    def exitGroupNormFunc(self, ctx:MathExprParser.GroupNormFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SMinFunc.
    def enterSMinFunc(self, ctx:MathExprParser.SMinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SMinFunc.
    def exitSMinFunc(self, ctx:MathExprParser.SMinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SMaxFunc.
    def enterSMaxFunc(self, ctx:MathExprParser.SMaxFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SMaxFunc.
    def exitSMaxFunc(self, ctx:MathExprParser.SMaxFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#MapFunc.
    def enterMapFunc(self, ctx:MathExprParser.MapFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#MapFunc.
    def exitMapFunc(self, ctx:MathExprParser.MapFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#EzConvFunc.
    def enterEzConvFunc(self, ctx:MathExprParser.EzConvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#EzConvFunc.
    def exitEzConvFunc(self, ctx:MathExprParser.EzConvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ConvFunc.
    def enterConvFunc(self, ctx:MathExprParser.ConvFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ConvFunc.
    def exitConvFunc(self, ctx:MathExprParser.ConvFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ReshapeFunc.
    def enterReshapeFunc(self, ctx:MathExprParser.ReshapeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ReshapeFunc.
    def exitReshapeFunc(self, ctx:MathExprParser.ReshapeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#SqueezeFunc.
    def enterSqueezeFunc(self, ctx:MathExprParser.SqueezeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#SqueezeFunc.
    def exitSqueezeFunc(self, ctx:MathExprParser.SqueezeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#UnsqueezeFunc.
    def enterUnsqueezeFunc(self, ctx:MathExprParser.UnsqueezeFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#UnsqueezeFunc.
    def exitUnsqueezeFunc(self, ctx:MathExprParser.UnsqueezeFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ConcatFunc.
    def enterConcatFunc(self, ctx:MathExprParser.ConcatFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ConcatFunc.
    def exitConcatFunc(self, ctx:MathExprParser.ConcatFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StackFunc.
    def enterStackFunc(self, ctx:MathExprParser.StackFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StackFunc.
    def exitStackFunc(self, ctx:MathExprParser.StackFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NonzeroFunc.
    def enterNonzeroFunc(self, ctx:MathExprParser.NonzeroFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NonzeroFunc.
    def exitNonzeroFunc(self, ctx:MathExprParser.NonzeroFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetChangedKeysFunc.
    def enterGetChangedKeysFunc(self, ctx:MathExprParser.GetChangedKeysFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetChangedKeysFunc.
    def exitGetChangedKeysFunc(self, ctx:MathExprParser.GetChangedKeysFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetAddedKeysFunc.
    def enterGetAddedKeysFunc(self, ctx:MathExprParser.GetAddedKeysFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetAddedKeysFunc.
    def exitGetAddedKeysFunc(self, ctx:MathExprParser.GetAddedKeysFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetRemovedKeysFunc.
    def enterGetRemovedKeysFunc(self, ctx:MathExprParser.GetRemovedKeysFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetRemovedKeysFunc.
    def exitGetRemovedKeysFunc(self, ctx:MathExprParser.GetRemovedKeysFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GetUnchangedKeysFunc.
    def enterGetUnchangedKeysFunc(self, ctx:MathExprParser.GetUnchangedKeysFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GetUnchangedKeysFunc.
    def exitGetUnchangedKeysFunc(self, ctx:MathExprParser.GetUnchangedKeysFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#NoiseFunc.
    def enterNoiseFunc(self, ctx:MathExprParser.NoiseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#NoiseFunc.
    def exitNoiseFunc(self, ctx:MathExprParser.NoiseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PinkNoiseFunc.
    def enterPinkNoiseFunc(self, ctx:MathExprParser.PinkNoiseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PinkNoiseFunc.
    def exitPinkNoiseFunc(self, ctx:MathExprParser.PinkNoiseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BrownNoiseFunc.
    def enterBrownNoiseFunc(self, ctx:MathExprParser.BrownNoiseFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BrownNoiseFunc.
    def exitBrownNoiseFunc(self, ctx:MathExprParser.BrownNoiseFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RandFunc.
    def enterRandFunc(self, ctx:MathExprParser.RandFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RandFunc.
    def exitRandFunc(self, ctx:MathExprParser.RandFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#ExponentialFunc.
    def enterExponentialFunc(self, ctx:MathExprParser.ExponentialFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#ExponentialFunc.
    def exitExponentialFunc(self, ctx:MathExprParser.ExponentialFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BernoulliFunc.
    def enterBernoulliFunc(self, ctx:MathExprParser.BernoulliFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BernoulliFunc.
    def exitBernoulliFunc(self, ctx:MathExprParser.BernoulliFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PoissonFunc.
    def enterPoissonFunc(self, ctx:MathExprParser.PoissonFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PoissonFunc.
    def exitPoissonFunc(self, ctx:MathExprParser.PoissonFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CauchyFunc.
    def enterCauchyFunc(self, ctx:MathExprParser.CauchyFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CauchyFunc.
    def exitCauchyFunc(self, ctx:MathExprParser.CauchyFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LogNormalFunc.
    def enterLogNormalFunc(self, ctx:MathExprParser.LogNormalFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LogNormalFunc.
    def exitLogNormalFunc(self, ctx:MathExprParser.LogNormalFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GammaDistFunc.
    def enterGammaDistFunc(self, ctx:MathExprParser.GammaDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GammaDistFunc.
    def exitGammaDistFunc(self, ctx:MathExprParser.GammaDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BetaDistFunc.
    def enterBetaDistFunc(self, ctx:MathExprParser.BetaDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BetaDistFunc.
    def exitBetaDistFunc(self, ctx:MathExprParser.BetaDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#LaplaceDistFunc.
    def enterLaplaceDistFunc(self, ctx:MathExprParser.LaplaceDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#LaplaceDistFunc.
    def exitLaplaceDistFunc(self, ctx:MathExprParser.LaplaceDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#GumbelDistFunc.
    def enterGumbelDistFunc(self, ctx:MathExprParser.GumbelDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#GumbelDistFunc.
    def exitGumbelDistFunc(self, ctx:MathExprParser.GumbelDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#WeibullDistFunc.
    def enterWeibullDistFunc(self, ctx:MathExprParser.WeibullDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#WeibullDistFunc.
    def exitWeibullDistFunc(self, ctx:MathExprParser.WeibullDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#Chi2DistFunc.
    def enterChi2DistFunc(self, ctx:MathExprParser.Chi2DistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#Chi2DistFunc.
    def exitChi2DistFunc(self, ctx:MathExprParser.Chi2DistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#StudentTDistFunc.
    def enterStudentTDistFunc(self, ctx:MathExprParser.StudentTDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#StudentTDistFunc.
    def exitStudentTDistFunc(self, ctx:MathExprParser.StudentTDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#BinomialDistFunc.
    def enterBinomialDistFunc(self, ctx:MathExprParser.BinomialDistFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#BinomialDistFunc.
    def exitBinomialDistFunc(self, ctx:MathExprParser.BinomialDistFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PerlinFunc.
    def enterPerlinFunc(self, ctx:MathExprParser.PerlinFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PerlinFunc.
    def exitPerlinFunc(self, ctx:MathExprParser.PerlinFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#CellularFunc.
    def enterCellularFunc(self, ctx:MathExprParser.CellularFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#CellularFunc.
    def exitCellularFunc(self, ctx:MathExprParser.CellularFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#PlasmaFunc.
    def enterPlasmaFunc(self, ctx:MathExprParser.PlasmaFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#PlasmaFunc.
    def exitPlasmaFunc(self, ctx:MathExprParser.PlasmaFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#RidgedFunc.
    def enterRidgedFunc(self, ctx:MathExprParser.RidgedFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#RidgedFunc.
    def exitRidgedFunc(self, ctx:MathExprParser.RidgedFuncContext):
        pass


    # Enter a parse tree produced by MathExprParser#DomainWarpFunc.
    def enterDomainWarpFunc(self, ctx:MathExprParser.DomainWarpFuncContext):
        pass

    # Exit a parse tree produced by MathExprParser#DomainWarpFunc.
    def exitDomainWarpFunc(self, ctx:MathExprParser.DomainWarpFuncContext):
        pass



del MathExprParser